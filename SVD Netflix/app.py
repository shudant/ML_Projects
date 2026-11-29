from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle
import os
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, 'svd_model.pkl'), 'rb') as f:
    model = pickle.load(f)

movies = pd.read_csv(
    os.path.join(BASE_DIR, 'DATA', 'Copy of movie_titles.csv'),
    encoding='ISO-8859-1',
    header=None,
    names=['Movie_Id', 'Year', 'Name'],
    usecols=[0, 1, 2]
)

# Simple cache so repeated searches load instantly
poster_cache = {}

def fetch_movie_poster(movie_title, year):
    cache_key = f"{movie_title}_{year}"
    if cache_key in poster_cache:
        return poster_cache[cache_key]

    fallback = "https://placeholder.com"
    try:
        query = f"{movie_title} {int(year) if pd.notna(year) else ''} movie poster"
        url = f"https://bing.com{requests.utils.quote(query)}&first=1"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        
        res = requests.get(url, headers=headers, timeout=4)
        soup = BeautifulSoup(res.text, "html.parser")
        
        for img in soup.find_all("img", class_="mimg"):
            src = img.get("src") or img.get("data-src")
            if src and src.startswith("http"):
                poster_cache[cache_key] = src
                return src
    except Exception:
        pass

    poster_cache[cache_key] = fallback
    return fallback

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()
        user_id = int(data['user_id'])
        num_recs = int(data['num_recs'])

        df = movies.copy()
        df['Predicted_Rating'] = df['Movie_Id'].apply(lambda x: model.predict(user_id, x).est)

        top_movies = df.sort_values(by='Predicted_Rating', ascending=False).head(num_recs)
        results = top_movies[['Name', 'Year', 'Predicted_Rating']].to_dict(orient='records')

        # Fetch all posters in parallel so it loads in ~1 second
        with ThreadPoolExecutor(max_workers=10) as executor:
            posters = list(executor.map(lambda m: fetch_movie_poster(m['Name'], m['Year']), results))

        for movie, poster_url in zip(results, posters):
            movie['Poster'] = poster_url
            movie['Year'] = int(movie['Year']) if pd.notna(movie['Year']) else 'N/A'

        return jsonify({'recommendations': results})

    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
