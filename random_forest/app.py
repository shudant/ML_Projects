import os
from flask import Flask, render_template, request
import joblib
import pandas as pd

app = Flask(__name__)

# Get the exact directory where app.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load model and columns using full paths
model = joblib.load(os.path.join(BASE_DIR, 'churn_model.pkl'))
model_columns = joblib.load(os.path.join(BASE_DIR, 'model_columns.pkl'))

@app.route('/', methods=['GET', 'POST'])
def home():
    prediction_text = None
    form_data = {'tenure': 12, 'MonthlyCharges': 50.00, 'TotalCharges': 600.00}

    if request.method == 'POST':
        form_data = request.form
        input_df = pd.DataFrame(0, index=[0], columns=model_columns)

        if 'tenure' in input_df.columns:
            input_df['tenure'] = float(request.form.get('tenure', 0))
        if 'MonthlyCharges' in input_df.columns:
            input_df['MonthlyCharges'] = float(request.form.get('MonthlyCharges', 0))
        if 'TotalCharges' in input_df.columns:
            input_df['TotalCharges'] = float(request.form.get('TotalCharges', 0))

        prob = model.predict_proba(input_df)[0][1]
        pred = model.predict(input_df)[0]

        if pred == 1:
            prediction_text = f"High Churn Risk ({prob:.1%} probability)"
        else:
            prediction_text = f"Low Churn Risk ({prob:.1%} probability)"

    return render_template('index.html', prediction=prediction_text, form_data=form_data)

if __name__ == '__main__':
    app.run(debug=True)
