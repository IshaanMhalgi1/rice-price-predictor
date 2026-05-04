import pandas as pd
import psycopg2

df = pd.read_csv("daily.csv")
df.columns = df.columns.str.lower()
df['arrival_date'] = pd.to_datetime(df['arrival_date'], errors='coerce')
df['grade'] = df['grade'].str.lower().str.strip()

df = df.sort_values(['state','market','variety','arrival_date'])
df = df[[
    "state",
    "district",
    "market",
    "variety",
    "grade",
    "arrival_date",
    "modal_price",
    "rainfall"
]]
conn = psycopg2.connect(
    dbname="riceprice",
    user="postgres",
    password="ishaan67",
    host="localhost",
    port="5432"
)

cur = conn.cursor()

cur.executemany("""
    INSERT INTO mandi_prices (
        state, district, market, variety, grade, date, modal_price, rainfall
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
""", df.values.tolist())

conn.commit()
cur.close()
conn.close()

print("✅ Data inserted")