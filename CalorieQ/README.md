# CalorieQ

**AI-powered food recognition and calorie estimation**

CalorieQ is a Flask web application that classifies food images using a fine-tuned MobileNetV2 model and estimates calories and macronutrients based on a user-selected portion size.

## Features

- Food image classification across 101 categories
- Prediction confidence and image preview
- Estimated calories, protein, carbohydrates and fat by portion size
- Local nutrition data with optional USDA FoodData Central API lookup
- Responsive dashboard and analysis results
- One-click Windows launcher

## Tech stack

| Layer | Technologies |
| --- | --- |
| Machine learning | TensorFlow, Keras, MobileNetV2 |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Data | NumPy, pandas, CSV, JSON |
| External API | USDA FoodData Central |

## How it works

1. Upload a food image and select its estimated weight in grams.
2. The application resizes and preprocesses the image.
3. The trained model predicts one of 101 food classes.
4. Nutrition data is retrieved from the local CSV when a match exists, or from USDA FoodData Central when an API key is configured.
5. Estimated nutritional values are scaled to the selected portion size and displayed alongside the prediction.

## Quick start on Windows

1. Install 64-bit Python 3.11 if needed.
2. Clone this repository or download and extract the ZIP.
3. Double-click `start.bat`.
4. Wait for the initial dependency installation and model loading.
5. Open http://127.0.0.1:5000 if the browser does not open automatically.

The first run requires internet access to install Python dependencies. Later runs reuse the virtual environment. Keep the launcher window open while using the application; press Ctrl+C to stop.

### Manual setup

From the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe launch.py
```

On macOS/Linux, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` instead of the Windows executable.

### Optional API configuration

Copy `.env.example` to `.env` and enter a USDA FoodData Central API key from https://fdc.nal.usda.gov/api-key-signup.

```env
USDA_API_KEY=your_api_key_here
```

Without a key, the application can return nutrition estimates only when the food matches its local CSV. Do not commit your real `.env` file.

## Project structure

```text
CalorieQ/
├── app.py                     # Flask routes and inference
├── launch.py                  # Local server and browser launcher
├── start.bat                  # One-click Windows setup and launch
├── fine_tuned_food_model.h5    # Trained classifier
├── class_indices.json         # Model class mapping
├── nutrition_data.csv         # Local nutrition reference
├── requirements.txt           # Python dependencies
├── .env.example               # Configuration template
├── .gitignore                 # Excludes local and private files
├── static/
│   ├── script.js
│   └── style.css
└── templates/
    ├── index.html
    ├── dashboard.html
    └── result.html
```

## Model and limitations

The application uses a MobileNetV2 classifier fine-tuned for 101 food categories. The model outputs the most likely single food class; it does not automatically measure food weight or identify every item in a mixed meal. The confidence value is not a guaranteed accuracy score. Nutrition values are estimates and depend on the selected portion and available reference data.

## Future improvements

- Multi-food recognition
- Improved portion estimation
- Larger nutrition dataset
- Meal history
- Cloud deployment

## Original project credit

Rohan — B.Tech, Artificial Intelligence & Machine Learning.
