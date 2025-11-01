import matplotlib.pyplot as plt
import os

def ensure_folder(path):
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder)

def save_multi_bar(df, col_list, districts, out="static/multi_bar.png"):
    """
    Creates and saves multi-row bar charts for selected columns/districts.
    """
    ensure_folder(out)
    fig, axs = plt.subplots(nrows=len(col_list), figsize=(10, 4 * len(col_list)))
    if len(col_list) == 1:
        axs = [axs]
    for i, col in enumerate(col_list):
        vals = [df[df["district_name"] == d][col].iloc[0] if not df[df["district_name"] == d].empty else 0 for d in districts]
        axs[i].bar(districts, vals, color="skyblue")
        axs[i].set_title(col.replace("_", " ").title())
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out

def save_single_bar(df, col, districts, out="static/bar.png"):
    """
    Saves a single bar chart for a given column and districts.
    """
    ensure_folder(out)
    vals = [df[df["district_name"] == d][col].iloc[0] if not df[df["district_name"] == d].empty else 0 for d in districts]
    plt.figure(figsize=(10, 6))
    plt.bar(districts, vals, color="steelblue")
    plt.title(f"{col.replace('_',' ').title()} Comparison")
    plt.xlabel("District")
    plt.ylabel(col.replace("_", " ").title())
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out

def save_line_chart(x, y, x_label="X", y_label="Y", title="", out="static/line.png"):
    """
    Saves a line chart from data.
    """
    ensure_folder(out)
    plt.figure(figsize=(8, 5))
    plt.plot(x, y, marker="o")
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out

def save_grid_plot(dfs, cols, titles, out="static/grid.png"):
    """
    Accepts a list of dataframes and columns for a comparison grid plot.
    """
    ensure_folder(out)
    n = len(dfs)
    fig, axs = plt.subplots(1, n, figsize=(6 * n, 5))
    if n == 1:
        axs = [axs]
    for i, (df, col, title) in enumerate(zip(dfs, cols, titles)):
        df.plot(kind="bar", y=col, ax=axs[i], legend=False)
        axs[i].set_title(title)
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out
