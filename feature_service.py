from fastapi import FastAPI
import pandas as pd
import psycopg2

app = FastAPI()
def compute_features(df):

    if df.empty:
        return {
            "error": "No data found even after fallback"
        }
def run_query(conn, state, district=None, market=None, variety=None, grade=None):
    conditions = []
    params = []

    if state:
        conditions.append("LOWER(state) = LOWER(%s)")
        params.append(state)

    if district:
        conditions.append("LOWER(district) = LOWER(%s)")
        params.append(district)

    if market:
        conditions.append("LOWER(market) = LOWER(%s)")
        params.append(market)

    if variety:
        conditions.append("LOWER(variety) = LOWER(%s)")
        params.append(variety)

    if grade:
        conditions.append("LOWER(grade) = LOWER(%s)")
        params.append(grade)

    where_clause = " AND ".join(conditions)

    query = f"""
        SELECT date, modal_price, rainfall
        FROM mandi_prices
        WHERE {where_clause}
        ORDER BY date DESC
        LIMIT 60
    """

    df = pd.read_sql(query, conn, params=tuple(params))
    return df
def get_history(state, district, market, variety, grade):
    conn = psycopg2.connect("dbname=riceprice user=postgres password=ishaan67")

    queries = [
        (state, district, market, variety, grade),     # exact
        (state, district, market, variety, None),      # remove grade
        (state, district, market, None, None),         # remove variety
        (state, district, None, None, None),           # district level
        (state, None, None, None, None),               # state level (IMPORTANT)
    ]

    for q in queries:
        df = run_query(conn, *q)

        print("Trying:", q, "→ Rows:", len(df))

        if len(df) >= 20:
            print("Using this level:", q)

            df["date"] = pd.to_datetime(df["date"])
            df = df.sort_values("date")
            df["rainfall"] = df["rainfall"].fillna(0)

            conn.close()
            return df

    # If nothing worked
    conn.close()
    return pd.DataFrame()

def compute_features(df):
    df["lag_1"] = df["modal_price"].shift(1)
    df["lag_3"] = df["modal_price"].shift(3)
    df["lag_7"] = df["modal_price"].shift(7)
    df["lag_14"] = df["modal_price"].shift(14)

    df["rolling_mean_7"] = df["modal_price"].shift(1).rolling(7).mean()
    df["rolling_std_7"] = df["modal_price"].shift(1).rolling(7).std()

    df["rain_lag_1"] = df["rainfall"].shift(1)
    df["rain_lag_3"] = df["rainfall"].shift(3)

    df["rain_7"] = df["rainfall"].shift(1).rolling(7).sum()
    df["rain_14"] = df["rainfall"].shift(1).rolling(14).sum()

    df = df.dropna(subset=["lag_14"])
    print("Rows fetched:", len(df))
    if df.empty:
        return {
            "error": "No data found for this query"
        }
    if df.shape[0] < 15:
        return {
            "error": "Not enough historical data",
            "rows": int(df.shape[0])
        }
    latest = df.iloc[-1]

    return {
        "lag_1": latest["lag_1"],
        "lag_3": latest["lag_3"],
        "lag_7": latest["lag_7"],
        "lag_14": latest["lag_14"],
        "rolling_std_7": latest["rolling_std_7"],
        "rain_lag_1": latest["rain_lag_1"],
        "rain_lag_3": latest["rain_lag_3"],
        "rain_7": latest["rain_7"],
        "rain_14": latest["rain_14"],
        "rainfall": latest["rainfall"]
    }

@app.post("/features")
def get_features(data: dict):
    df = get_history(
        data["state"],
        data["district"],
        data["market"],
        data["variety"],
        data["grade"]
    )

    features = compute_features(df)

    return {
        **data,
        **features
    }