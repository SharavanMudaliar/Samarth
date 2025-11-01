import pandas as pd
from sklearn.linear_model import LinearRegression
from scipy.stats import pearsonr

def linear_trend(df, x_col, y_col):
    """
    Fits a linear regression trendline to the given x and y columns.
    Returns slope, intercept, and R^2 score.
    """
    df_sorted = df.sort_values(by=x_col)
    X = df_sorted[x_col].values.reshape(-1, 1)
    y = df_sorted[y_col].values
    model = LinearRegression().fit(X, y)
    slope = float(model.coef_[0])
    intercept = float(model.intercept_)
    score = float(model.score(X, y))
    return {"slope": slope, "intercept": intercept, "score": score}

def detect_outliers(df, col):
    """
    Returns a DataFrame of outliers in the given column (beyond 2 standard deviations from mean).
    """
    mean = df[col].mean()
    std = df[col].std()
    outliers = df[(df[col] < mean - 2 * std) | (df[col] > mean + 2 * std)]
    return outliers

def pearson_correlation(df, col1, col2):
    """
    Computes Pearson correlation between two columns in a DataFrame.
    """
    arr1 = df[col1].dropna()
    arr2 = df[col2].dropna()
    if len(arr1) < 2 or len(arr2) < 2:
        return None
    corr, p = pearsonr(arr1, arr2)
    return {"correlation": corr, "p_value": p}

def correlate_rainfall_and_crop(rain_df, crop_df, region_col, region_val, year_col, crop_value_col, rain_value_col):
    """
    Merges rainfall and crop production data for a region, computes Pearson correlation.
    """
    r_df = rain_df[(rain_df[region_col].str.upper() == region_val.upper())]
    c_df = crop_df[(crop_df[region_col].str.upper() == region_val.upper())]
    merged = pd.merge(c_df, r_df, on=year_col)
    if len(merged) < 2:
        return "Insufficient data for correlation"
    corr_info = pearson_correlation(merged, rain_value_col, crop_value_col)
    if corr_info is None:
        return "No correlation result"
    return f"Pearson correlation between rainfall and crop: {round(corr_info['correlation'], 2)} (p={round(corr_info['p_value'], 3)})"

def rolling_stat(df, col, window=3):
    """
    Returns rolling mean and std for a column.
    """
    mean = df[col].rolling(window=window).mean()
    std = df[col].rolling(window=window).std()
    return pd.DataFrame({"mean": mean, "std": std})

def summary_stats(df, cols):
    """
    Returns descriptive statistics for a list of columns.
    """
    return df[cols].describe()
