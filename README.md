# 🐾 AI Pet Health Analyzer

[![CI](https://github.com/harshith1432/AI-Pet-Health-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/AI-Pet-Health-Analyzer/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

A full-stack AI-powered web application that allows users to upload photos of their dogs or cats to detect potential health issues and receive first-aid guidance and vet recommendations.

## 🎯 Project Goal
To provide pet owners with immediate, preliminary assessment of visible injuries or symptoms (like wounds, bleeding, inflammation) and guide them on necessary first-aid steps and urgency of veterinary visits.

**⚠️ DISCLAIMER:** This tool provides first-aid guidance and preliminary analysis only. It is **NOT** a substitute for professional veterinary diagnosis. Always consult a licensed veterinarian for health concerns.

## 🛠️ Tech Stack
- **Backend**: Python, Flask, OpenCV (Image Processing), PostgreSQL (Database)
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **AI/ML**: 
    - Rule-based detection (OpenCV) for redness and contrast analysis.
    - Integration ready for Hugging Face API (`google/vit-base-patch16-224` or similar).

## ✨ Features
- **Image Analysis**: Detects possible bleeding (redness) and necrosis/infection (dark spots).
- **Instant Results**: Returns condition, severity, causes, first-aid advice, and urgency.
- **Vet Recommendations**: Locates or helps search for nearby veterinary clinics based on user location.
- **Responsive UI**: Clean, modern interface compatible with mobile and desktop.
- **Database Logging**: Saves analysis history to a PostgreSQL database.

## 📂 Project Structure
```
pet-health-analyzer/
├── app.py              # Flask backend application
├── uploads/            # Directory for uploaded images
├── templates/
│   ├── index.html      # Home page template
│   └── result.html     # Analysis results template
├── static/
│   ├── styles.css      # Custom styling
│   └── script.js       # Frontend logic
└── README.md           # Project documentation
```

## 🚀 Setup & Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation
1. **Clone the repository**
   ```bash
   git clone https://github.com/harshith1432/AI-Pet-Health-Analyzer.git
   cd AI-Pet-Health-Analyzer
   ```

2. **Install Dependencies**
   ```bash
   pip install flask opencv-python psycopg2-binary requests
   ```

3. **Run the Application**
   ```bash
   python app.py
   ```

4. **Access the App**
   Open your browser and navigate to: `http://127.0.0.1:5000`

## 💡 How It Works
1. **Upload**: Select an image of your pet's affected area.
2. **Analysis**: The backend processes the image using computer vision techniques to identify anomalies like excessive redness or dark patches.
3. **Report**: You receive a structured report with severity levels (Low, Moderate, High) and actionable advice.
4. **Action**: Use the "Find Vet" feature to locate professional help if the severity is high.

## 🛡️ License
This project is for educational purposes.

---
*Built with ❤️ for pets.*
