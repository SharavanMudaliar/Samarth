import matplotlib.pyplot as plt
import os
import numpy as np
import plotly.express as px

def ensure_folder(path):
    folder = os.path.dirname(path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder)

def pie_chart(labels, sizes, out_path="static/pie.png"):
    ensure_folder(out_path)
    plt.figure(figsize=(7,7))
    plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=140)
    plt.axis('equal')
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return out_path

def grouped_bar_chart(df, districts, col_list, out_path="static/grouped_bar.png"):
    ensure_folder(out_path)
    vals = {col: [df[df["district_name"] == d][col].iloc[0] if not df[df["district_name"] == d].empty else 0
                  for d in districts] for col in col_list}
    x = np.arange(len(districts))
    width = 0.8 / len(col_list)
    plt.figure(figsize=(12, 6))
    for i, col in enumerate(col_list):
        plt.bar(x + i*width, vals[col], width=width, label=col.replace('_', ' ').title())
    plt.xticks(x + width * (len(col_list)/2), districts)
    plt.ylabel("Value")
    plt.xlabel("District")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return out_path

def scatter_plot(df, x_col, y_col, out_path="static/scatter.png"):
    ensure_folder(out_path)
    plt.figure(figsize=(8,6))
    plt.scatter(df[x_col], df[y_col], c="orange")
    plt.xlabel(x_col.replace('_', ' ').title())
    plt.ylabel(y_col.replace('_', ' ').title())
    plt.title(f"{y_col} vs {x_col}")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return out_path

def box_plot(df, col, by, out_path="static/box.png"):
    ensure_folder(out_path)
    plt.figure(figsize=(10,6))
    df.boxplot(column=col, by=by)
    plt.title(f"Boxplot of {col} by {by}")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return out_path

def save_single_bar(df, col, districts, out="static/bar.png"):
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

def production_trend_chart(df, district, prod_cols, out_path="static/trend.png"):
    sub = df[df["district_name"] == district]
    if sub.empty:
        return None
    row = sub.iloc[0]
    vals = [row[c] for c in prod_cols]
    plt.figure(figsize=(8, 5))
    plt.plot(prod_cols, vals, marker="o")
    plt.title(f"Production Trend in {district}")
    plt.xlabel("Production Column")
    plt.ylabel("Production")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return out_path

def line_chart(x, y, x_label="X", y_label="Y", title="", out="static/line.png"):
    ensure_folder(out)
    plt.figure(figsize=(8,5))
    plt.plot(x, y, marker="o")
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out

def rolling_line_chart(df, col, window=3, out="static/rolling_line.png"):
    ensure_folder(out)
    roll_mean = df[col].rolling(window=window).mean()
    plt.figure(figsize=(10,6))
    plt.plot(df.index, df[col], label="value", marker="o")
    plt.plot(df.index, roll_mean, label=f"Rolling mean ({window})", linestyle="--")
    plt.title(f"Rolling Average ({window}) of {col}")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return out

def interactive_plot(df, x, y, color=None):
    # plotly interactive scatter plot
    fig = px.scatter(df, x=x, y=y, color=color, title=f"{y} vs {x}")
    fig.show()

def stats_table(df, cols):
    return df[cols].describe()

# Alias for legacy Flask code
bar_chart = save_single_bar

__all__ = [
    "pie_chart", "grouped_bar_chart", "scatter_plot", "box_plot",
    "save_single_bar", "bar_chart", "production_trend_chart",
    "line_chart", "rolling_line_chart", "interactive_plot", "stats_table"
]
