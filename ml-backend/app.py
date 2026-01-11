from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import pickle
import os

try:
    from calorie_calculator import calculate_calories, classify_bmi, get_workout_recommendation
except ImportError:
    def calculate_calories(*args, **kwargs):
        return 2000

    def classify_bmi(bmi):
        if bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal"
        elif bmi < 30:
            return "Overweight"
        else:
            return "Obese"

    def get_workout_recommendation(*args, **kwargs):
        return ["Walking", "Stretching"]

try:
    from enhanced_ai_assistant import ai_assistant
except ImportError:
    class DummyAI:
        def process_message(self, user_id, message, context):
            return "AI service not connected yet."

        def get_conversation_history(self, user_id):
            return []

        def clear_conversation_history(self, user_id):
            pass

    ai_assistant = DummyAI()



app = Flask(__name__)
CORS(app)

# Model folder
MODEL_PATH = "models"
os.makedirs(MODEL_PATH, exist_ok=True)

# Load or init model
try:
    with open(os.path.join(MODEL_PATH, "calorie_model.pkl"), "rb") as f:
        calorie_model = pickle.load(f)
    with open(os.path.join(MODEL_PATH, "scaler.pkl"), "rb") as f:
        scaler = pickle.load(f)
except Exception:
    calorie_model = RandomForestRegressor(n_estimators=100, random_state=42)
    scaler = StandardScaler()


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ML Service is running"})


@app.route("/api/calculate-bmi", methods=["POST"])
def calculate_bmi():
    try:
        data = request.json
        weight = float(data["weight"])
        height = float(data["height"])  # cm

        height_m = height / 100
        bmi = weight / (height_m ** 2)

        return jsonify({
            "bmi": round(bmi, 2),
            "category": classify_bmi(bmi),
            "status": "success"
        })
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


@app.route("/api/calculate-calories", methods=["POST"])
def calculate_daily_calories():
    try:
        data = request.json
        calories = calculate_calories(
            int(data["age"]),
            data["gender"],
            float(data["weight"]),
            float(data["height"]),
            data["activity_level"],
            data["goal"]
        )

        return jsonify({"daily_calories": calories, "status": "success"})
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


@app.route("/api/recommend-workout", methods=["POST"])
def recommend_workout():
    try:
        data = request.json
        workout = get_workout_recommendation(
            float(data["bmi"]),
            data["goal"],
            data["fitness_level"],
            data.get("available_equipment", [])
        )

        return jsonify({"workout_plan": workout, "status": "success"})
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


@app.route("/api/analyze-food", methods=["POST"])
def analyze_food():
    try:
        food_items = request.json["food_items"]
        analysis = []

        for item in food_items:
            calories = len(item) * 10
            analysis.append({
                "food": item,
                "calories": calories,
                "protein": round(calories * 0.3 / 4, 2),
                "carbs": round(calories * 0.5 / 4, 2),
                "fats": round(calories * 0.2 / 9, 2)
            })

        return jsonify({"analysis": analysis, "status": "success"})
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


@app.route("/api/ai-chat", methods=["POST"])
def ai_chat():
    try:
        data = request.json
        response = ai_assistant.process_message(
            data.get("user_id", "default"),
            data["message"],
            data.get("user_context", {})
        )

        history = ai_assistant.get_conversation_history(data.get("user_id", "default"))

        return jsonify({
            "response": response,
            "conversation_history": history[-10:],
            "status": "success"
        })
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


@app.route("/api/ai-clear-history", methods=["POST"])
def clear_history():
    try:
        user_id = request.json.get("user_id", "default")
        ai_assistant.clear_conversation_history(user_id)
        return jsonify({"message": "History cleared", "status": "success"})
    except Exception as e:
        return jsonify({"error": str(e), "status": "error"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
