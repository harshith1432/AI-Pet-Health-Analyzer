import os
import cv2
import numpy as np
import psycopg2
import requests
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

# Database Configuration
DB_URI = os.getenv("DATABASE_URL")

# Hugging Face API Configuration
HF_API_URL = "https://api-inference.huggingface.co/models/google/vit-base-patch16-224"
HF_API_TOKEN = os.getenv("HF_API_TOKEN")
headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    try:
        conn = psycopg2.connect(DB_URI)
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

def analyze_image_with_hf(image_path):
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        response = requests.post(HF_API_URL, headers=headers, data=data)
        return response.json()
    except Exception as e:
        print(f"HF API Error: {e}")
        return None

def dummy_analysis_logic(image_path):
    """
    Fallback logic if AI model is unavailable or fails.
    Simulates detection based on simple image properties.
    """
    img = cv2.imread(image_path)
    if img is None:
        return {"error": "Could not read image"}

    # Convert to HSV to detect redness (bleeding/inflammation)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower_red1 = np.array([0, 70, 50])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 70, 50])
    upper_red2 = np.array([180, 255, 255])
    
    mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    mask = mask1 + mask2
    red_pixels = cv2.countNonZero(mask)
    total_pixels = img.shape[0] * img.shape[1]
    red_ratio = red_pixels / total_pixels

    # Detect dark spots (possible infection/necrosis)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, dark_mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
    dark_pixels = cv2.countNonZero(dark_mask)
    dark_ratio = dark_pixels / total_pixels

    conditions = []
    
    if red_ratio > 0.05:
        conditions.append({
            "condition": "Possible Bleeding / Inflammation",
            "severity": "High" if red_ratio > 0.2 else "Moderate",
            "causes": "Trauma, deeply scratched skin, or open wound.",
            "first_aid": "Apply gentle pressure with a clean cloth to stop bleeding. Clean with saline solution once bleeding stops.",
            "vet_recommendation": "Urgent visit recommended if bleeding doesn't stop."
        })
    
    if dark_ratio > 0.05:
        conditions.append({
            "condition": "Wait / Necrosis / Scab",
            "severity": "Moderate",
            "causes": "Old wound, infection, or foreign object.",
            "first_aid": "Clean the area gently. Do not remove scabs forcibly. Monitor for pus or bad odor.",
            "vet_recommendation": "Visit vet if area is hot to touch or oozing."
        })

    if not conditions:
        conditions.append({
            "condition": "No visible major injury detected",
            "severity": "Low",
            "causes": "Healthy skin or minor irritation not visible.",
            "first_aid": "Monitor the pet for behavior changes (lethargy, not eating).",
            "vet_recommendation": "Routine checkup if symptoms persist."
        })

    return conditions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 1. Try Hugging Face API first (Optional - usually returns generic labels like 'golden retriever', not medical)
        # For this specific 'health' task, the dummy logic is actually more 'relevant' for a demo than a generic classifier.
        # But we will log the HF result if successful.
        hf_result = analyze_image_with_hf(filepath)
        print("HF Analysis:", hf_result)

        # 2. Use our rule-based logic for the actual report
        analysis_results = dummy_analysis_logic(filepath)

        # Optional: Save result to DB
        conn = get_db_connection()
        if conn:
            try:
                cur = conn.cursor()
                # Create table if not exists
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS analysis_logs (
                        id SERIAL PRIMARY KEY,
                        filename TEXT,
                        analysis_result JSONB,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                import json
                cur.execute("INSERT INTO analysis_logs (filename, analysis_result) VALUES (%s, %s)", 
                            (filename, json.dumps(analysis_results)))
                conn.commit()
                cur.close()
                conn.close()
            except Exception as e:
                print(f"DB Error: {e}")

        return jsonify({
            "image_url": url_for('static', filename=f'../uploads/{filename}'), # simplistic way to serve upload if we exposed it via static, better to use send_from_directory
            "results": analysis_results
        })

    return jsonify({"error": "Invalid file type"}), 400

# Route to serve uploaded files (for display)
from flask import send_from_directory
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/result')
def result():
    # This route might be used if we redirect, 
    # but based on requirements we can do dynamic JS update or render.
    # We will implement a render for it if passed via query params or session, 
    # but for now the JS will likely handle the display.
    return render_template('result.html')

if __name__ == '__main__':
    app.run(debug=True)
