"""
data_preprocessing.py
Simple loader and normalizer for the provided CSV dataset.
It attempts to detect common columns: Year, State, District, Crop, Production, Area, Rainfall.
Exports a cleaned pandas DataFrame and a small SQLite DB for fast queries.
"""
import pandas as pd
import sqlite3
import os

DATA_CSV = os.path.join(os.path.dirname(__file__),"..","data","Session_245_AU1628_1.1.csv")
DB_PATH = os.path.join(os.path.dirname(__file__),"..","data","processed.db")

def load_raw():
    df = pd.read_csv(DATA_CSV)
    return df

def normalize(df):
    # Lowercase columns for easier matching
    df.columns = [c.strip() for c in df.columns]
    colmap = {c.lower():c for c in df.columns}
    # try common columns
    # normalize names
    mapping = {}
    for k in colmap:
        if 'year' in k:
            mapping[colmap[k]] = 'Year'
        elif 'state' in k:
            mapping[colmap[k]] = 'State'
        elif 'district' in k:
            mapping[colmap[k]] = 'District'
        elif 'crop' in k or 'commodity' in k:
            mapping[colmap[k]] = 'Crop'
        elif 'production' in k and 'ton' in k or 'production' in k:
            mapping[colmap[k]] = 'Production'
        elif 'area' in k:
            mapping[colmap[k]] = 'Area'
        elif 'rain' in k:
            mapping[colmap[k]] = 'Rainfall'
    df = df.rename(columns=mapping)
    # Basic cleaning
    if 'Year' in df.columns:
        df['Year'] = pd.to_numeric(df['Year'], errors='coerce').astype('Int64')
    if 'Production' in df.columns:
        df['Production'] = pd.to_numeric(df['Production'].astype(str).str.replace(',',''), errors='coerce')
    return df

def to_sqlite(df):
    conn = sqlite3.connect(DB_PATH)
    df.to_sql('agri', conn, if_exists='replace', index=False)
    conn.close()
    return DB_PATH

def prepare():
    df = load_raw()
    df2 = normalize(df)
    db = to_sqlite(df2)
    return df2, db

if __name__ == "__main__":
    df, db = prepare()
    print("Prepared DB at", db)
    print("Columns detected:", df.columns.tolist())
