import streamlit as st
from data_loader.data_loader import DataLoader
from qa_engine.qa_engine import QASystem
from visuals.visuals import (
    production_trend_chart, save_single_bar, pie_chart,
    grouped_bar_chart, scatter_plot, box_plot, stats_table, bar_chart
)

def find_rainfall_column(columns):
    for c in columns:
        cstr = str(c).lower().strip()
        if "rain" in cstr and "agency" not in cstr and "date" not in cstr:
            return c
    return columns[0]

loader = DataLoader("data")
loader.load_all_csvs()
loader.load_rainfall()
system = QASystem(loader.dataframes)

st.set_page_config(page_title="Samarth Data Q&A Dashboard", layout="wide")

# APP HEADER
st.title("Samarth Data Q&A")

# Free-form text query box
user_query = st.text_input(
    "Ask any data question (try: 'highest rice', 'compare rice in Bagalkote and Raichur', 'production trend in Bagalkote'):"
)
if user_query:
    st.subheader("Q&A Answer")
    answer = system.search(user_query)
    st.write(answer)

st.sidebar.title("Samarth Q&A System")
query_type = st.sidebar.selectbox("Choose query type", [
    "Crop Stats",
    "Rainfall Stats",
    "Cross-domain Comparison",
    "Challenge Sample Query"
])

if query_type == "Crop Stats":
    crop_file = st.selectbox(
        "Choose crop file", [k for k in loader.dataframes.keys() if "crop" in k])
    df = loader.get_df(crop_file)
    district = st.selectbox("Select District", df["district_name"].unique())
    prod_cols = [c for c in df.columns if "production" in c]
    st.write("Production Stats", df[df["district_name"] == district][prod_cols])
    chart_path = production_trend_chart(df, district, prod_cols)
    st.image(chart_path, caption="Production Trend")
    st.subheader("All Visualizations")
    chart_type = st.selectbox("Chart type", ["Bar", "Pie", "Grouped Bar", "Boxplot"], key=f"stat_{district}")
    if chart_type == "Bar":
        chart_path = save_single_bar(df, prod_cols[0], [district], out=f"static/bar_{district}.png")
        st.image(chart_path, caption=f"Bar: {prod_cols[0]} in {district}")
    elif chart_type == "Pie":
        chart_path = pie_chart(prod_cols, [df[df["district_name"] == district][c].iloc[0] for c in prod_cols], out_path=f"static/pie_{district}.png")
        st.image(chart_path, caption="Pie: All Production Types")
    elif chart_type == "Grouped Bar" and len(prod_cols) > 1:
        chart_path = grouped_bar_chart(df, [district], prod_cols, out_path=f"static/grouped_{district}.png")
        st.image(chart_path, caption="Grouped Bar: All Production Types")
    elif chart_type == "Boxplot":
        if "state" in df.columns:
            chart_path = box_plot(df[df["district_name"] == district], prod_cols[0], by="year", out_path=f"static/box_{district}.png")
            st.image(chart_path, caption=f"Boxplot: {prod_cols[0]} by year")

elif query_type == "Rainfall Stats":
    rain_df = loader.get_df("rainfall_nrsc_vic")
    st.write("Rainfall columns (debug):", list(rain_df.columns))
    rainfall_col = find_rainfall_column(rain_df.columns)
    state = st.selectbox("Select State", rain_df["state"].unique())
    years = st.slider("Number of years", 1, 10, 5)
    all_years = sorted(rain_df["year"].unique())
    selected_years = all_years[-years:]
    subset = rain_df[(rain_df["state"].str.upper() == state.upper()) & (rain_df["year"].isin(selected_years))]
    avg = subset[rainfall_col].mean() if not subset.empty else 0
    st.write(f"Average rainfall in {state} for last {years} years ({min(selected_years)}–{max(selected_years)}): {avg} mm (Column: {rainfall_col})")
    st.dataframe(subset)
    st.subheader("Visualizations")
    chart_type = st.selectbox("Chart type", ["Bar", "Line", "Boxplot"], key=f"rain_{state}")
    if chart_type == "Bar":
        chart_path = bar_chart(subset, rainfall_col, subset["year"].astype(str).tolist(), out_path=f"static/bar_rain_{state}.png")
        st.image(chart_path, caption="Rainfall per Year")
    elif chart_type == "Line":
        st.line_chart(subset[["year", rainfall_col]].set_index("year"))
    elif chart_type == "Boxplot":
        chart_path = box_plot(subset, rainfall_col, by="year", out_path=f"static/box_rain_{state}.png")
        st.image(chart_path, caption="Boxplot: Rainfall by year")

elif query_type == "Cross-domain Comparison":
    crop_file = st.selectbox("Choose crop file", [k for k in loader.dataframes.keys() if "crop" in k])
    state1 = st.selectbox("State 1", loader.get_df("rainfall_nrsc_vic")["state"].unique())
    state2 = st.selectbox("State 2", loader.get_df("rainfall_nrsc_vic")["state"].unique())
    years = st.slider("Number of years", 1, 10, 5)
    top_n = st.slider("Top N districts", 1, 10, 3)
    prod_col = st.selectbox("Production column", [c for c in loader.get_df(crop_file).columns if "production" in c])
    st.write("Rainfall columns for debug:", list(loader.get_df("rainfall_nrsc_vic").columns))
    result = system.challenge_query(state1, state2, crop_df_key=crop_file, prod_col=prod_col, years=years, top_n=top_n)
    st.write(result)
    top_x = system.top_districts_crop(crop_file, state1, prod_col, years, top_n)
    top_y = system.top_districts_crop(crop_file, state2, prod_col, years, top_n)
    df = loader.get_df(crop_file)
    for state, top_vals in [(state1, top_x), (state2, top_y)]:
        if top_vals:
            dnames = [item[0] for item in top_vals]
            vals = [item[1] for item in top_vals]
            st.subheader(f"Visualizations for {state}")
            chart_type = st.selectbox("Chart type", ["Bar", "Pie", "Grouped Bar", "Boxplot"], key=f"chart_{state}")
            if chart_type == "Bar":
                chart_path = save_single_bar(df, prod_col, dnames, out=f"static/bar_{state}.png")
                st.image(chart_path, caption=f"Bar Chart: Top {top_n}")
            elif chart_type == "Pie":
                chart_path = pie_chart(dnames, vals, out_path=f"static/pie_{state}.png")
                st.image(chart_path, caption=f"Pie Chart: Top {top_n} share")
            elif chart_type == "Grouped Bar":
                chart_path = grouped_bar_chart(df, dnames, [prod_col], out_path=f"static/grouped_{state}.png")
                st.image(chart_path, caption="Grouped Bar")
            elif chart_type == "Boxplot":
                if "state" in df.columns:
                    chart_path = box_plot(df[df["state"].str.upper() == state.upper()], prod_col, by="district_name", out_path=f"static/box_{state}.png")
                    st.image(chart_path, caption=f"Boxplot: {prod_col} in {state}")
            st.write("**Stats Table:**")
            st.dataframe(stats_table(df[df["district_name"].isin(dnames)], [prod_col]))

elif query_type == "Challenge Sample Query":
    st.subheader("Example: Compare rainfall and top crop production between Karnataka and Maharashtra")
    years = st.slider("Years", 1, 10, 5)
    top_n = st.slider("Top N", 1, 10, 3)
    result = system.challenge_query("KARNATAKA", "MAHARASHTRA",
        "crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare",
        "all_seasons_production", years=years, top_n=top_n)
    st.write(result)
    top_x = system.top_districts_crop("crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare",
                                      "KARNATAKA", "all_seasons_production", years, top_n)
    top_y = system.top_districts_crop("crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare",
                                      "MAHARASHTRA", "all_seasons_production", years, top_n)
    df = loader.get_df("crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare")
    for state, top_vals in [("KARNATAKA", top_x), ("MAHARASHTRA", top_y)]:
        if top_vals:
            dnames = [item[0] for item in top_vals]
            vals = [item[1] for item in top_vals]
            st.subheader(f"Visualizations for {state}")
            chart_type = st.selectbox(
                "Chart type", ["Bar", "Pie", "Grouped Bar", "Boxplot"], key=f"chart_{state}_sample")
            if chart_type == "Bar":
                chart_path = save_single_bar(df, "all_seasons_production", dnames, out=f"static/bar_{state}.png")
                st.image(chart_path, caption=f"Bar Chart: Top {top_n}")
            elif chart_type == "Pie":
                chart_path = pie_chart(dnames, vals, out_path=f"static/pie_{state}.png")
                st.image(chart_path, caption=f"Pie Chart: Top {top_n} share")
            elif chart_type == "Grouped Bar":
                chart_path = grouped_bar_chart(df, dnames, ["all_seasons_production"], out_path=f"static/grouped_{state}.png")
                st.image(chart_path, caption="Grouped Bar")
            elif chart_type == "Boxplot":
                if "state" in df.columns:
                    chart_path = box_plot(df[df["state"].str.upper() == state.upper()], "all_seasons_production", by="district_name", out_path=f"static/box_{state}.png")
                    st.image(chart_path, caption=f"Boxplot: {state}")
            st.write("**Stats Table:**")
            st.dataframe(stats_table(df[df["district_name"].isin(dnames)], ["all_seasons_production"]))

st.divider()
st.markdown("#### Data Source Traceability:")
for k in loader.dataframes.keys():
    st.write(f"- {k}.csv")

st.sidebar.info("Demo: Crop trends, rainfall, cross-domain Q&A, all graphing options, and dataset traceability (Samarth).")
