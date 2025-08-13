from flask import Flask, request, jsonify
import numpy as np
import joblib
import cv2
from PIL import Image
import io
import os

app = Flask(__name__)

# Load trained model
MODEL_PATH = "models/model.pkl"
if not os.path.exists(MODEL_PATH):
    raise Exception(f"❌ Model file not found: {MODEL_PATH}")

model = joblib.load(MODEL_PATH)
CLASSES = model.classes_
IMAGE_SIZE = int(np.sqrt(model.n_features_in_))

@app.route("/analyze", methods=["POST"])
def analyze():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    image = Image.open(io.BytesIO(file.read())).convert("L")  # Convert to grayscale

    # Resize image to match model input size
    image_resized = image.resize((IMAGE_SIZE, IMAGE_SIZE))
    image_array = np.array(image_resized) / 255.0
    image_flattened = image_array.flatten().reshape(1, -1)

    # Predict
    probabilities = model.predict_proba(image_flattened)
    prediction_index = np.argmax(probabilities)
    max_confidence = np.max(probabilities) * 100
    predicted_class = CLASSES[prediction_index]

    # Convert image to OpenCV format for analysis
    image_cv = np.array(image)
    enhanced_image = cv2.equalizeHist(image_cv)

    mean_intensity = np.mean(enhanced_image)
    std_dev_intensity = np.std(enhanced_image)

    # Determine severity
    if mean_intensity > 150 and std_dev_intensity < 25:
        severity = "✅ Normal Healthy Retina"
    elif max_confidence < 45 and mean_intensity < 110 and std_dev_intensity > 60:
        severity = "⚠️ Severe Diabetic Retinopathy"
    elif max_confidence < 60 and mean_intensity < 130 and std_dev_intensity > 50:
        severity = "🟠 Moderate Diabetic Retinopathy"
    elif max_confidence < 80 and mean_intensity < 150 and std_dev_intensity > 30:
        severity = "🟡 Mild Diabetic Retinopathy"
    else:
        severity = "⚠️ No Significant Signs of Diabetic Retinopathy"

    return jsonify({
        "prediction": predicted_class,
        "confidence": f"{max_confidence:.2f}",
        "severity": severity
    })

if __name__ == "__main__":
    app.run(debug=True)
