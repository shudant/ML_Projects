document.getElementById('recommend-form').addEventListener('submit', async function (e) {
    e.preventDefault();

    const userId = document.getElementById('user_id').value;
    const numRecs = document.getElementById('num_recs').value;

    const loader = document.getElementById('loader');
    const resultsSection = document.getElementById('results-section');
    const movieGrid = document.getElementById('movie-grid');
    const errorMsg = document.getElementById('error-msg');
    const submitBtn = document.getElementById('submit-btn');

    // Reset UI state
    resultsSection.classList.add('hidden');
    errorMsg.classList.add('hidden');
    loader.classList.remove('hidden');
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing...';

    try {
        const response = await fetch('/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_id: parseInt(userId),
                num_recs: parseInt(numRecs)
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to fetch recommendations');
        }

        // Update header
        document.getElementById('results-title').textContent = 
            `Top ${data.recommendations.length} Picks for User #${userId}`;

        // Clear and populate grid
        movieGrid.innerHTML = '';
        data.recommendations.forEach((movie, index) => {
            const matchPercent = Math.round((movie.Predicted_Rating / 5) * 100);
            const card = document.createElement('div');
            card.className = 'movie-card';
            card.style.animationDelay = `${index * 0.05}s`;

            card.innerHTML = `
                <div class="poster-wrapper">
                    <span class="rank-badge">#${index + 1}</span>
                    <img src="${movie.Poster}" alt="${movie.Name}" class="movie-poster" loading="lazy">
                </div>
                <div class="card-body">
                    <div class="movie-title">${movie.Name}</div>
                    <div class="movie-meta">
                        <span class="year-tag">${movie.Year}</span>
                        <span class="rating-badge">★ ${movie.Predicted_Rating.toFixed(2)} (${matchPercent}%)</span>
                    </div>
                </div>
            `;
            movieGrid.appendChild(card);
        });
        
        resultsSection.classList.remove('hidden');

    } catch (error) {
        errorMsg.textContent = error.message;
        errorMsg.classList.remove('hidden');
    } finally {
        loader.classList.add('hidden');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Discover Movies';
    }
});
