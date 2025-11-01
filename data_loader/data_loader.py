import os
import glob
import pandas as pd
from typing import Dict, List

class DataLoader:
    def __init__(self, data_folder: str = "data"):
        self.data_folder = data_folder
        self.dataframes: Dict[str, pd.DataFrame] = {}

    def load_all_csvs(self) -> None:
        """
        Loads all CSV files in the data folder into a dictionary of DataFrames.
        Normalizes columns to lower-case, strips whitespace,
        replaces spaces and hyphens with underscores.
        Uses CSV file name (no extension) as key.
        """
        csv_files = glob.glob(os.path.join(self.data_folder, "*.csv"))
        for file in csv_files:
            df = pd.read_csv(file)
            df.columns = [c.strip().replace(" ", "_").replace("-", "_").lower() for c in df.columns]
            key = os.path.splitext(os.path.basename(file))[0].lower()
            self.dataframes[key] = df

    def get_df(self, name: str) -> pd.DataFrame:
        """
        Returns a DataFrame by standardized CSV name.
        """
        name = name.lower()
        return self.dataframes.get(name, pd.DataFrame())

    def merge_on_key(self, key: str = "district_name") -> pd.DataFrame:
        """
        Merges all DataFrames in the dictionary on a shared key.
        Columns from different files get suffixed.
        """
        dfs = list(self.dataframes.values())
        assert dfs, "No DataFrames loaded yet!"
        merged = dfs[0]
        for i, df in enumerate(dfs[1:], 1):
            merged = pd.merge(merged, df, on=key, how="outer", suffixes=('', f'_file{i}'))
        print(f"Merged into {merged.shape[0]} rows, {merged.shape[1]} columns")
        return merged

    def missing_value_report(self) -> Dict[str, float]:
        """
        Returns a report of percentage missing values for each loaded DataFrame.
        """
        mv = {}
        for name, df in self.dataframes.items():
            total_cells = df.size
            missing = df.isnull().sum().sum()
            mv[name] = round((missing / total_cells) * 100, 2)
        return mv

    def info(self) -> None:
        """
        Prints info about all loaded datasets.
        """
        for name, df in self.dataframes.items():
            print(f"{name} — {df.shape[0]:,} rows, {df.shape[1]:,} columns")
            print("Columns:", list(df.columns))
            print('-' * 40)

    def load_rainfall(self, filename="rainfall_nrsc_vic.csv"):
        """
        Loads your rainfall CSV using a custom name for NRSC VIC model.
        """
        path = os.path.join(self.data_folder, filename)
        if os.path.isfile(path):
            df = pd.read_csv(path)
            df.columns = [c.strip().replace(" ", "_").replace("-", "_").lower() for c in df.columns]
            self.dataframes["rainfall_nrsc_vic"] = df

# Usage:
# loader = DataLoader("data")
# loader.load_all_csvs()
# loader.load_rainfall()  # Only if you want to force manual loading
# loader.info()
# merged_df = loader.merge_on_key("district_name")
# print(loader.missing_value_report())
