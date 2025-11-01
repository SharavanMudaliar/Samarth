import pandas as pd
import os

def save_df(df: pd.DataFrame, path: str, fmt: str = "csv"):
    if fmt == "csv":
        df.to_csv(path, index=False)
    elif fmt == "excel":
        df.to_excel(path, index=False)
    else:
        raise ValueError("Unknown format")

def load_large_csv(path: str, chunksize: int = 100000):
    return pd.read_csv(path, chunksize=chunksize)

def deduplicate_on(df: pd.DataFrame, col: str):
    before = df.shape[0]
    df2 = df.drop_duplicates(subset=[col])
    print(f"Deduplicated {before-df2.shape[0]} rows")
    return df2

def get_unique(df: pd.DataFrame, col: str) -> List:
    return df[col].dropna().unique().tolist()
