# ✈️ Flight Delay Prediction & Airline Analytics System

## 🚀 Overview
This project predicts whether a flight will be delayed using Machine Learning and provides airline performance insights.

It combines:
- Historical flight data (BTS dataset)
- Machine Learning (Random Forest)
- Real-time API integration
- Interactive dashboard (Streamlit)

---

## 🧠 Features
- 🔍 Real-time flight prediction using API
- 🛠 Manual prediction mode (fallback system)
- 📊 Airline-wise analytics dashboard
- 📉 Delay distribution & distance analysis
- ⭐ Reliability score for airlines
- 🛫 Route-based insights

---

## ⚙️ Tech Stack
- Python
- Pandas
- Scikit-learn
- Streamlit
- API Integration

---

## 🤖 Machine Learning
- Model: Random Forest Classifier
- Accuracy: ~91%
- Target: Delay (>15 minutes)

---

## 📁 Project Structure
app.py → Streamlit dashboard
main.py → Model training
api_utils.py → API integration
clean_flight_data.csv → Dataset

---

## ▶️ Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```
---
Model file is not uploaded due to GitHub size limits.
Run main.py to generate model locally.
