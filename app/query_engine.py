"""
query_engine.py
A lightweight query engine that interprets simple natural language questions
and runs pandas/sqlite queries on the processed data. Returns answer text and sources.
"""
import re, os
import pandas as pd
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__),"..","data","processed.db")
CSV_PATH = os.path.join(os.path.dirname(__file__),"..","data","Session_245_AU1628_1.1.csv")

def load_df():
    try:
        df = pd.read_sql("SELECT * FROM agri", sqlite3.connect(DB_PATH))
    except Exception:
        df = pd.read_csv(CSV_PATH)
    return df

def extract_states(text):
    # naive: look for 'in <State>' or list of known states; fallback: titlecase words with known state list
    states = []
    # simple regex for "in State" or "state X and state Y"
    matches = re.findall(r'in ([A-Za-z ]+?)(?:[,?]| and | for |$)', text)
    for m in matches:
        states.append(m.strip())
    # also capture "Compare the average annual rainfall in State_X and State_Y"
    and_match = re.findall(r'([A-Za-z ]+?) and ([A-Za-z ]+?)', text)
    for a,b in and_match:
        states.append(a.strip())
        states.append(b.strip())
    return list(dict.fromkeys([s for s in states if len(s.split())<=4]))  # dedupe

def extract_years(text):
    years = re.findall(r'20\d{2}', text)
    return [int(y) for y in years]

def extract_numbers(text):
    nums = re.findall(r'\b(\d+)\b', text)
    return [int(n) for n in nums]

def top_crops_by_state(df, state, year=None, topn=5):
    d = df.copy()
    d = d[d['State'].str.lower().str.strip() == state.lower().strip()] if 'State' in d.columns else df
    if year and 'Year' in d.columns:
        d = d[d['Year'] == year]
    if 'Crop' in d.columns and 'Production' in d.columns:
        grp = d.groupby('Crop', dropna=True)['Production'].sum().reset_index().sort_values('Production', ascending=False)
        return grp.head(topn)
    return pd.DataFrame()

def compare_rainfall(df, state_x, state_y, years=None):
    # requires Rainfall column
    if 'Rainfall' not in df.columns:
        return None
    d = df.copy()
    res = {}
    for s in [state_x, state_y]:
        ds = d[d['State'].str.lower().str.strip() == s.lower().strip()]
        if years:
            ds = ds[ds['Year'].isin(years)]
        avg = ds['Rainfall'].mean()
        res[s] = avg
    return res

def answer_question(text):
    df = load_df()
    text_l = text.lower()
    sources = [CSV_PATH]
    # handle top crops question
    if 'top' in text_l and 'crop' in text_l:
        states = extract_states(text)
        nums = extract_numbers(text)
        topn = nums[0] if nums else 5
        year = extract_years(text)
        ans = ""
        for s in states:
            table = top_crops_by_state(df, s, year=year[0] if year else None, topn=topn)
            ans += f"Top {topn} crops in {s}:\n"
            if table.empty:
                ans += "  No data found for this state/year.\n"
            else:
                for _,row in table.iterrows():
                    ans += f"  {row['Crop']}: {row['Production']}\n"
        return ans, sources
    # compare rainfall
    if 'rainfall' in text_l or 'rain fall' in text_l or 'rain' in text_l:
        states = extract_states(text)
        years = extract_years(text)
        if len(states) >= 2:
            years_list = years if years else None
            res = compare_rainfall(df, states[0], states[1], years=years_list)
            if res is None:
                return "Rainfall column not found in dataset. Unable to compare.", sources
            ans = f"Average Rainfall comparison for {states[0]} vs {states[1]}:\n"
            for s,val in res.items():
                ans += f"  {s}: {val:.2f}\n" if val==val else f"  {s}: No data\n"
            return ans, sources
    # district max/min crop production
    if 'district' in text_l and 'production' in text_l:
        # naive parsing
        years = extract_years(text)
        crops = re.findall(r'crop[: ]? ?([A-Za-z0-9 \-]+)', text, re.IGNORECASE)
        # fallback: look for 'Crop_Z' style or last word 'Crop_Z'
        cropname = None
        if crops:
            cropname = crops[0].strip()
        else:
            # try to find capitalized words after 'of'
            m = re.search(r'production of ([A-Za-z ]+?) in', text, re.IGNORECASE)
            if m:
                cropname = m.group(1).strip()
        d = df.copy()
        if cropname and 'Crop' in d.columns and 'Production' in d.columns:
            d = d[d['Crop'].str.lower().str.contains(cropname.lower())]
            if years and 'Year' in d.columns:
                d = d[d['Year'] == years[0]]
            # group by district
            if 'District' in d.columns:
                grp = d.groupby('District')['Production'].sum().reset_index()
                maxd = grp.loc[grp['Production'].idxmax()]
                mind = grp.loc[grp['Production'].idxmin()]
                ans = f"For crop '{cropname}' in year {years[0] if years else 'most recent available'}:\n"
                ans += f"  Highest production district: {maxd['District']} ({maxd['Production']})\n"
                ans += f"  Lowest production district: {mind['District']} ({mind['Production']})\n"
                return ans, sources
        return "Could not find crop/district production data in dataset.", sources

    # default: echo
    return "Sorry, I couldn't parse that question precisely. Try a simpler query like 'Top 5 crops in Madhya Pradesh in 2020' or 'Compare rainfall in StateA and StateB for 2018-2020'.", sources
