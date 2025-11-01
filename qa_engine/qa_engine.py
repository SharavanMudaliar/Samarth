import pandas as pd
import re
from fuzzywuzzy import process
from typing import List, Dict

class QASystem:
    def __init__(self, dataframes: Dict[str, pd.DataFrame]):
        self.dataframes = dataframes

    def fuzzy_match(self, name: str, names: List[str]) -> str:
        result = process.extractOne(name, names)
        return result[0] if result and result[1] > 70 else name

    def get_max(self, df: pd.DataFrame, col: str) -> str:
        idx = df[col].idxmax()
        row = df.iloc[idx]
        return row["district_name"], row[col]

    def get_min(self, df: pd.DataFrame, col: str) -> str:
        idx = df[col].idxmin()
        row = df.iloc[idx]
        return row["district_name"], row[col]

    def compare(self, df: pd.DataFrame, col: str, n1: str, n2: str) -> str:
        names = df["district_name"].tolist()
        n1 = self.fuzzy_match(n1, names)
        n2 = self.fuzzy_match(n2, names)
        v1 = df[df["district_name"] == n1][col].iloc[0]
        v2 = df[df["district_name"] == n2][col].iloc[0]
        return f"{n1}: {v1}, {n2}: {v2}"

    def trend(self, df: pd.DataFrame, district: str, col: str, year_col: str = "year") -> Dict:
        dmatch = self.fuzzy_match(district, df["district_name"].tolist())
        sub = df[df["district_name"] == dmatch]
        trend = dict(zip(sub[year_col], sub[col]))
        return trend

    def top_bottom_n(self, df: pd.DataFrame, col: str, n: int = 5, top=True) -> Dict:
        series = df.groupby("district_name")[col].sum().sort_values(ascending=not top)
        return dict(series.head(n))

    def search(self, query: str) -> str:
        q = query.lower().strip()

        # Rice, Maize, Spice keys (change if your names differ)
        rice_key = "crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"
        maize_key = "crop_maize_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"
        spice_key = "district_wise_area_production_yield_value_spice_crops"
        rainfall_key = "rainfall_nrsc_vic"

        # 1. Highest/lowest production or yield for crop
        if "highest rice" in q:
            df = self.dataframes[rice_key]
            d, v = self.get_max(df, "all_seasons_production")
            return f"Highest rice production: {d} ({v} tonnes)"
        if "highest maize" in q:
            df = self.dataframes[maize_key]
            d, v = self.get_max(df, "all_seasons_production")
            return f"Highest maize production: {d} ({v} tonnes)"
        if "highest spice" in q:
            df = self.dataframes[spice_key]
            d, v = self.get_max(df, "production")
            return f"Highest spice production: {d} ({v} tonnes)"
        if "lowest rainfall" in q:
            df = self.dataframes[rainfall_key]
            d, v = self.get_min(df, "rainfall")
            return f"Lowest rainfall: {d} ({v} mm)"

        # 2. Sum/total production for DISTRICT and YEAR
        m = re.match(r".*total.*production.*for ([\w\s]+) in (\d{4})", q)
        if m:
            dist, year = m.group(1).strip().upper(), int(m.group(2))
            df = self.dataframes[rice_key]
            val = df[(df["district_name"] == dist) & (df["year"] == year)]["all_seasons_production"].sum()
            return f"Total rice production in {dist}, {year}: {val}"

        # 3. Average yield in DISTRICT
        m = re.match(r".*average.*yield.*in ([\w\s]+)", q)
        if m:
            dist = m.group(1).strip().upper()
            df = self.dataframes[rice_key]
            val = df[df["district_name"] == dist]["yield_in_kgs_hectare"].mean()
            return f"Average rice yield in {dist}: {val:.2f} kg/hectare"

        # 4. Area under cultivation for spice crops in STATE
        m = re.match(r"area.*under.*spice.*in ([\w\s]+)", q)
        if m:
            state = m.group(1).strip().upper()
            df = self.dataframes[spice_key]
            val = df[df["state"].str.upper() == state]["area"].sum() if "state" in df.columns else df["area"].sum()
            return f"Spice area in {state}: {val}"

        # 5. Compare crop in DISTRICT1 and DISTRICT2
        m = re.match(r"compare ([\w]+) production in ([\w\s]+) and ([\w\s]+)", q)
        if m:
            crop, d1, d2 = m.group(1), m.group(2), m.group(3)
            key = f"crop_{crop.lower()}_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"
            df = self.dataframes.get(key, None)
            if df is not None:
                result = self.compare(df, "all_seasons_production", d1, d2)
                return f"Production comparison: {result}"

        # 6. Rainfall compare for STATE1 and STATE2
        m = re.match(r"compare rainfall in ([\w\s]+) and ([\w\s]+)", q)
        if m:
            s1, s2 = m.group(1).strip(), m.group(2).strip()
            df = self.dataframes[rainfall_key]
            v1 = df[df["state"].str.upper() == s1.upper()]["rainfall"].mean()
            v2 = df[df["state"].str.upper() == s2.upper()]["rainfall"].mean()
            return f"Average rainfall: {s1}: {v1:.2f} mm, {s2}: {v2:.2f} mm"

        # 7. Which district had highest paddy yield last year
        if "highest paddy yield last year" in q:
            df = self.dataframes[rice_key]
            last_year = df["year"].max()
            df_last = df[df["year"] == last_year]
            d, v = self.get_max(df_last, "yield_in_kgs_hectare")
            return f"Highest paddy yield in {last_year}: {d} ({v} kg/hectare)"

        # 8. Production trend for DISTRICT
        m = re.match(r"production trend in ([\w\s]+)", q)
        if m:
            dist = m.group(1).strip()
            df = self.dataframes[rice_key]
            trend = self.trend(df, dist, "all_seasons_production", "year")
            return f"Production trend for {dist}: {trend}"

        # 9. Rainfall trend for STATE
        m = re.match(r"rainfall trend in ([\w\s]+)", q)
        if m:
            state = m.group(1).strip()
            df = self.dataframes[rainfall_key]
            sub = df[df["state"].str.upper() == state.upper()]
            trend = dict(zip(sub["year"], sub["rainfall"]))
            return f"Rainfall trend for {state}: {trend}"

        # 10. How did maize yields change over years in STATE
        m = re.match(r"how did maize yields change over years in ([\w\s]+)", q)
        if m:
            state = m.group(1).strip()
            df = self.dataframes[maize_key]
            sub = df[df["district_name"].str.upper().str.contains(state.upper())]
            trend = dict(zip(sub["year"], sub["yield_in_kgs_hectare"]))
            return f"Maize yield trend in {state}: {trend}"

        # 11. Top/bottom N districts for crop production
        m = re.match(r"(top|bottom) (\d+) districts for ([\w]+) production", q)
        if m:
            pos, n, crop = m.group(1), int(m.group(2)), m.group(3)
            key = f"crop_{crop.lower()}_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"
            df = self.dataframes.get(key, None)
            if df is not None:
                tb = self.top_bottom_n(df, "all_seasons_production", n, top=(pos=="top"))
                return f"{pos.title()} {n} districts for {crop}: {tb}"

        # 12. Districts with highest rainfall growth
        if "districts with the highest rainfall growth" in q:
            df = self.dataframes[rainfall_key]
            # Example: difference between most recent and oldest year for all districts
            growth = {}
            for dist, group in df.groupby("district_name"):
                yrs = group.sort_values("year")
                if len(yrs) >= 2:
                    growth[dist] = yrs["rainfall"].iloc[-1] - yrs["rainfall"].iloc[0]
            growth_sorted = dict(sorted(growth.items(), key=lambda x: x[1], reverse=True)[:5])
            return f"Districts with highest rainfall growth: {growth_sorted}"

        return "Query not supported yet."
