# Breast Cancer Detection Backend

This project represents the backend system for a Breast Cancer Detection platform.
It is developed using FastAPI and is responsible for handling image uploads,
validation, preprocessing, and AI model integration.

---

## Project Overview

The backend system performs the following tasks:

- Secure image upload (JPG / JPEG / PNG)
- File size validation
- Image integrity verification
- Dimension validation
- Basic ultrasound-like detection (grayscale heuristic)
- Structured API responses
- Modular architecture ready for AI integration

---

## Project Structure

BC_DETECTION_BACKEND/

app/
- main.py
- routes/
  - predict.py
- utils/
  - validators.py
- __init__.py

requirements.txt  
.gitignore  

---

## Installation

1. Clone the repository:

   git clone https://github.com/YOUR_USERNAME/breast-cancer-backend.git

2. Navigate to the project directory:

   cd breast-cancer-backend

3. (Optional) Create a virtual environment:

   python -m venv venv

4. Activate the virtual environment:

   Windows:
   venv\Scripts\activate

5. Install required packages:

   pip install -r requirements.txt

---

## Running the Server

Start the development server using:

   uvicorn app.main:app --reload

The API will run at:

   http://127.0.0.1:8000

API documentation (Swagger UI):

   http://127.0.0.1:8000/docs

---

## Current Endpoint

POST /predict

Accepts:
- Image file (JPG / JPEG / PNG)

Returns:
- Filename
- Image width
- Image height
- Ultrasound-like detection result
- Placeholder for AI prediction (integration in progress)

---

## AI Integration

The system is structured to support:

- Primary classification (Normal / Abnormal)
- Secondary classification (Benign / Malignant)
- Segmentation model integration (e.g., U-Net)

The architecture allows easy replacement of the mock prediction layer
with the final trained AI model once completed.

---

## Security Measures

- File type validation
- Content-type validation
- Image verification using PIL
- File size limitation
- Dimension validation

---

## Academic Context

This backend system is part of a university graduation project focused on
AI-based medical image analysis for breast cancer detection.