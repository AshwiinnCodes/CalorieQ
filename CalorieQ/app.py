import os
import secrets
import json
import pandas as pd
import numpy as np
import requests
from flask import Flask, render_template, request, jsonify, url_for
from werkzeug.utils import secure_filename
from tensorflow import keras
from dotenv import load_dotenv
import time

# ========================== Environment & Config ==========================
load_dotenv()
USDA_API_KEY = os.getenv("USDA_API_KEY")

# Flask app configuration
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB upload limit
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY') or secrets.token_hex(32)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Globals
model = None
class_indices = None


# ========================== Helper Functions ==========================
def allowed_file(filename):
    """Check allowed file types"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_model_and_data():
    """Load model and corrected class indices"""
    global model, class_indices
    try:
        model_path = 'fine_tuned_food_model.h5'
        if os.path.exists(model_path):
            model = keras.models.load_model(model_path)
            print("✅ Fine-tuned model loaded successfully!")
        else:
            print(f"❌ Model file {model_path} not found!")

        if os.path.exists("class_indices.json"):
            with open("class_indices.json", "r") as f:
                class_indices_data = json.load(f)
            # Convert {food_name: index} → {index: food_name}
            class_indices = {int(v): k for k, v in class_indices_data.items()}
            print(f"✅ Class indices loaded successfully! Total classes: {len(class_indices)}")
        else:
            print("⚠️ class_indices.json not found — predictions may be unnamed.")
            class_indices = {}

    except Exception as e:
        print(f"❌ Error loading model/data: {e}")


def preprocess_image(img_path, target_size=(224, 224)):
    """Prepare image for prediction"""
    try:
        img = keras.utils.load_img(img_path, target_size=target_size)
        img_array = keras.utils.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        return img_array / 255.0
    except Exception as e:
        print(f"⚠️ Error preprocessing image: {e}")
        return None


def predict_food(image_path):
    """Predict food from uploaded image"""
    if model is None:
        print("⚠️ Model not loaded.")
        return None, 0.0
    try:
        img_array = preprocess_image(image_path)
        predictions = model.predict(img_array, verbose=0)
        idx = np.argmax(predictions[0])
        confidence = float(predictions[0][idx])
        food_name = class_indices.get(idx, "Unknown")

        # Beautify label
        if food_name != "Unknown":
            food_name = food_name.replace("_", " ").title()

        print(f"🍽 Predicted: {food_name} ({confidence:.2f})")
        return food_name, confidence

    except Exception as e:
        print(f"❌ Error predicting food: {e}")
        return None, 0.0


# ========================== Nutrition Info (USDA API + CSV fallback) ==========================
def get_nutrition_info(food_name, portion_size=100):
    """Fetch nutrition info using USDA FoodData Central API"""
    try:
        # 1️⃣ Local CSV fallback
        csv_path = "nutrition_data.csv"
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            match = df[df["Food"].str.lower() == food_name.lower()]
            if not match.empty:
                print(f"📦 Found '{food_name}' in local CSV data")
                base = {
                    "Calories": float(match["Calories"].iloc[0]),
                    "Protein": float(match["Protein"].iloc[0]),
                    "Carbs": float(match["Carbs"].iloc[0]),
                    "Fat": float(match["Fat"].iloc[0]),
                }
                factor = portion_size / 100.0
                total = {k: round(v * factor, 1) for k, v in base.items()}
                return {
                    "per_100g": base,
                    "total": total,
                    "portion_size": portion_size,
                    "source": "local"
                }

        # 2️⃣ Fetch from USDA API
        if not USDA_API_KEY:
            print("⚠️ USDA_API_KEY missing in .env")
            return None

        print(f"🌐 Fetching '{food_name}' from USDA API...")
        search_url = f"https://api.nal.usda.gov/fdc/v1/foods/search"
        params = {
            "query": food_name,
            "pageSize": 1,
            "api_key": USDA_API_KEY
        }

        res = requests.get(search_url, params=params, timeout=10)
        if res.status_code != 200:
            print(f"⚠️ USDA API request failed ({res.status_code})")
            return None

        data = res.json()
        if "foods" not in data or not data["foods"]:
            print(f"⚠️ No USDA data found for '{food_name}'")
            return None

        nutrients = data["foods"][0].get("foodNutrients", [])
        nutrition = {"Calories": 0, "Protein": 0, "Carbs": 0, "Fat": 0}

        for n in nutrients:
            name = n.get("nutrientName", "").lower()
            if "energy" in name or "calorie" in name:
                nutrition["Calories"] = round(n.get("value", 0), 1)
            elif "protein" in name:
                nutrition["Protein"] = round(n.get("value", 0), 1)
            elif "carbohydrate" in name:
                nutrition["Carbs"] = round(n.get("value", 0), 1)
            elif "fat" in name:
                nutrition["Fat"] = round(n.get("value", 0), 1)

        factor = portion_size / 100.0
        total = {k: round(v * factor, 1) for k, v in nutrition.items()}

        print(f"✅ USDA data fetched successfully for '{food_name}'")
        return {
            "per_100g": nutrition,
            "total": total,
            "portion_size": portion_size,
            "source": "usda"
        }

    except Exception as e:
        print(f"❌ Error fetching USDA data: {e}")
        return None


# ========================== Flask Routes ==========================
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400

        portion_size = min(max(request.form.get('portion_size', 100, type=int), 50), 500)

        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filename = f"{int(time.time())}_{secure_filename(file.filename)}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500

        food_name, confidence = predict_food(filepath)
        nutrition_info = get_nutrition_info(food_name, portion_size)

        result_data = {
            'image_path': url_for('static', filename=f'uploads/{filename}'),
            'food_name': food_name,
            'confidence': round(confidence * 100, 2),
            'nutrition_info': nutrition_info,
            'portion_size': portion_size
        }

        return render_template('result.html', **result_data)

    except Exception as e:
        print(f"Error in /predict route: {e}")
        return jsonify({'error': str(e)}), 500


# ========================== Main ==========================
if __name__ == '__main__':
    print("🚀 Starting CalorieQ Flask server...")
    load_model_and_data()
    app.run(debug=False, host='127.0.0.1', port=5000)
