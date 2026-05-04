from fastapi import FastAPI
import joblib
import numpy as np
import pandas as pd
import requests
from fastapi.middleware.cors import CORSMiddleware
import json
import psycopg2


with open("state_district_map.json") as f:
    state_district_map = json.load(f)

with open("district_market_map.json") as f:
    district_market_map = json.load(f)

state_enc_map = joblib.load("state_enc.pkl")
variety_enc_map = joblib.load("variety_enc.pkl")
district_enc_map = joblib.load("district_enc.pkl")
grade_enc_map = joblib.load("grade_enc.pkl")
global_mean = joblib.load("global_mean.pkl")
bundle = joblib.load("model_bundle.pkl")
model = bundle["model"]
feature_list = bundle["features"]

app = FastAPI()
FEATURE_SERVICE_URL = "http://localhost:8001/features"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # dev only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Rice Price Prediction API is running"}

@app.get("/states")
def get_states():
    return list(state_district_map.keys())

@app.get("/districts")
def get_districts(state: str):
    return state_district_map.get(state.lower(), [])

@app.get("/markets")
def get_markets(district: str):
    return district_market_map.get(district.lower(), [])

@app.get("/varieties")
def get_varieties():
    conn = psycopg2.connect(dbname="riceprice",
    user="postgres",
    password="ishaan67",
    host="localhost",
    port="5432")
    cur = conn.cursor()
    

    cur.execute("""
        SELECT DISTINCT LOWER(variety) AS variety
FROM mandi_prices
ORDER BY variety;
    """)

    rows = cur.fetchall()
    return [r[0] for r in rows]

@app.get("/grades")
def get_grades():
    return list(grade_enc_map.keys())

@app.post("/predict")

def predict(data: dict):
    
    day_of_week = pd.to_datetime(data["date"]).dayofweek
    month = pd.to_datetime(data["date"]).month
    year = pd.to_datetime(data["date"]).year
    
    feature_response = requests.post(FEATURE_SERVICE_URL, json=data)

    print("STATUS:", feature_response.status_code)
    print("RAW RESPONSE:", feature_response.text)

    try:
        features = feature_response.json()
    except Exception:
        return {
            "error": "Feature service returned invalid JSON",
            "raw": feature_response.text
        }
    lag_1 = features["lag_1"]
    if "lag_1" not in features:
        return {
            "error": "No historical data for this selection",
            "details": features
    }
    lag_3 = features["lag_3"]
    lag_7 = features["lag_7"]
    lag_14 = features["lag_14"]

    rain_lag_1 = features["rain_lag_1"]
    rain_lag_3 = features["rain_lag_3"]
    rain_7 = features["rain_7"]
    rain_14 = features["rain_14"]
    rainfall = features["rainfall"]
    trend = lag_1 - lag_3

    rolling_std_7 = features["rolling_std_7"]
    rain_price = rainfall * lag_1

    state_enc = state_enc_map.get(features["state"], global_mean)
    variety_enc = variety_enc_map.get(features["variety"], global_mean)
    district_enc = district_enc_map.get(features["district"], global_mean)
    grade_enc = grade_enc_map.get(features["grade"], global_mean)

    feature_dict = {
    "lag_1": lag_1,
    "lag_3": lag_3,
    "lag_7": lag_7,
    "lag_14": lag_14,

    "trend": trend,
    "rolling_std_7": rolling_std_7,

    "rain_lag_1": rain_lag_1,
    "rain_lag_3": rain_lag_3,
    "rain_7": rain_7,
    "rain_14": rain_14,

    "rain_price": rain_price,

    "day_of_week": day_of_week,
    "month": month,
    "year": year,

    "state_enc": state_enc,
    "variety_enc": variety_enc,
    "district_enc": district_enc,
    "grade_enc": grade_enc
}
    X = np.array([[feature_dict[f] for f in feature_list]])
    pred_log = model.predict(X)[0]
    prediction = np.expm1(pred_log)

    return {"predicted_price": float(prediction)}