# backend/app.py
from flask import Flask, request, jsonify
# from pubchem_utils import lookup_pubchem
from ingredient_parser import parse_ingredient_list
# from scraping_utils import scrape_ewg_for_info  # optional
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe" 

from flask_cors import CORS
from PIL import Image
import io
import requests
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

app = Flask(__name__)
CORS(app)


# --- Cached PubChem Lookup ---
@lru_cache(maxsize=500)
def cached_lookup_pubchem(name: str):
    return lookup_pubchem(name)

import joblib

# Load Random Forest model and TF-IDF vectorizer
vectorizer = joblib.load("vectorizer_rf.pkl")
model = joblib.load("toxicity_model_rf.pkl")

# Function to predict toxicity
def predict_toxicity(ingredient: str):
    # --- Optional high-risk override ---
    high_risk = ["mercury", "lead", "arsenic", "asbestos"]
    if any(risk in ingredient.lower() for risk in high_risk):
        return "High"
    
    vec = vectorizer.transform([ingredient])
    return model.predict(vec)[0]

def product_verdict_weighted(toxicity_levels):
    score_map = {"Low": 1, "Medium": 2, "High": 3}
    if not toxicity_levels:
        return "Unknown"
    
    avg_score = sum(score_map.get(l,1) for l in toxicity_levels) / len(toxicity_levels)
    
    if avg_score > 2.5:    # mostly High
        return "Not Usable"
    elif avg_score > 1.5:  # mostly Medium
        return "Use with Caution"
    else:                   # mostly Low
        return "Safe/Usable"


@app.route("/api/lookup")
def lookup():
    name = request.args.get("name", "").strip()

    if not name:
        return jsonify({"error": "No ingredient provided"}), 400

    level = predict_toxicity(name)

    result = {
        "ingredient": name,
        "toxicity_level": level
    }
    return jsonify(result)



@app.route("/api/parse", methods=["POST"])
def api_parse():
    data = request.get_json(force=True)
    text = data.get("text", "")
    ingredients = parse_ingredient_list(text)

    results = []
    levels = []
    for ing in ingredients:
        level = predict_toxicity(ing)
        levels.append(level)
        results.append({
            "ingredient": ing,
            "toxicity_level": level
        })

    verdict = product_verdict_weighted(levels)

    return jsonify({
        "ingredients": results,
        "product_verdict": verdict
    })



@app.route("/api/ocr", methods=["POST"])
def api_ocr():
    """
    Accepts multipart/form-data with file field "image".
    Runs pytesseract and returns extracted text and parsed ingredients.
    """
    if 'image' not in request.files:
        return jsonify({"error": "no image uploaded"}), 400
    file = request.files['image']
    img_bytes = file.read()
    image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    text = pytesseract.image_to_string(image)
    ingredients = parse_ingredient_list(text)
    return jsonify({"ocr_text": text, "ingredients": ingredients})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
