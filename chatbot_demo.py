import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import io
from datetime import datetime
from fpdf import FPDF
from streamlit_folium import st_folium
import folium
import requests

# --- Always INIT session state keys before anything else
if "log" not in st.session_state:
    st.session_state["log"] = []

# --- PDF export function (no change)
def summary_to_pdf(summary, filename="report.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=10)
    for line in summary:
        pdf.cell(0, 8, line, ln=True)
    out = io.BytesIO()
    pdf.output(out)
    out.seek(0)
    return out

st.set_page_config(page_title="AnyAPI Data Insight Studio", layout="centered")
st.title("Universal Data Insight Suite: Upload, Analyze, Compare, Export, Ask Any LLM")

st.markdown("""
**Features:**  
- Upload/compare up to 3 CSVs; filter, annotate, download, and preview  
- Summary: describe, download as TXT or PDF  
- Visualize: Line, Bar, Grouped/Stacked, Scatter, Boxplot, Heatmap, Pie  
- Geospatial: plot data if latitude/longitude present  
- Universal LLM Q&A: Ask any model: Gemini, GPT-4, Claude, Azure, custom endpoint  
---
""")

# --- LLM Provider Dropdown
llm_provider = st.sidebar.selectbox(
    "Choose LLM Provider",
    [
        "Google Gemini (recommended)",
        "OpenAI ChatGPT/GPT-4",
        "Anthropic Claude",
        "Azure OpenAI",
        "Custom/Other"
    ]
)

if llm_provider == "Google Gemini (recommended)":
    base_endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-pro:generateContent?key="
    endpoint_display = base_endpoint + "[YOUR_API_KEY]"
    api_instructions = "Paste your Gemini API key:"
elif llm_provider == "OpenAI ChatGPT/GPT-4":
    base_endpoint = "https://api.openai.com/v1/chat/completions"
    endpoint_display = base_endpoint
    api_instructions = "Paste your OpenAI API key (sk-...):"
elif llm_provider == "Anthropic Claude":
    base_endpoint = "https://api.anthropic.com/v1/messages"
    endpoint_display = base_endpoint
    api_instructions = "Paste your Anthropic Claude API key:"
elif llm_provider == "Azure OpenAI":
    base_endpoint = "https://YOUR-RESOURCE-NAME.openai.azure.com/openai/deployments/YOUR-DEPLOYMENT-NAME/chat/completions?api-version=2023-03-15-preview"
    endpoint_display = base_endpoint
    api_instructions = "Paste your Azure OpenAI API key:"
else:
    base_endpoint = st.sidebar.text_input("Custom Endpoint URL", value="", key="customllm")
    endpoint_display = base_endpoint
    api_instructions = "Paste your API key if needed:"

st.sidebar.markdown(f"<span style='font-size:90%;color:blue;'>**Endpoint:**<br> `{endpoint_display}`</span>", unsafe_allow_html=True)
llm_key = st.sidebar.text_input(api_instructions, value="", type="password")

# Tables upload/pick
csv_files = [f for f in os.listdir("data") if f.lower().endswith(".csv")]
upload_csvs = st.file_uploader("Upload CSV(s) (up to 3)", type=["csv"], accept_multiple_files=True)
file_choices = csv_files + [f.name for f in upload_csvs] if upload_csvs else csv_files
n_files = min(3, len(file_choices))
filenames = [st.selectbox(f"Table {i+1}", ["- Select -"]+file_choices, index=0) for i in range(n_files)]
dfs = []
for i, f in enumerate(filenames):
    df = None
    if f and f != "- Select -":
        if f in csv_files:
            df = pd.read_csv(os.path.join("data", f))
        elif upload_csvs:
            for upf in upload_csvs:
                if upf.name == f:
                    df = pd.read_csv(upf)
    dfs.append(df)

for i, (name, df) in enumerate(zip(filenames, dfs)):
    if df is not None and name != "- Select -":
        st.markdown(f"##### [{name}] Table {i + 1}")
        st.dataframe(df.head(12))
        st.download_button(f"[Download Table {i+1} CSV]", df.to_csv(index=False), file_name=f"{name}_full.csv")
        st.download_button(f"[Download Table {i+1} Preview TXT]", df.head(50).to_string(), file_name=f"{name}_preview.txt")

# Two-table compare/merge
if sum(df is not None for df in dfs) == 2:
    nA, nB = [i for i, df in enumerate(dfs) if df is not None]
    shared_cols = list(set(dfs[nA].columns).intersection(set(dfs[nB].columns)))
    if shared_cols:
        compare_col = st.selectbox("Compare/Merge Two Tables on...", shared_cols)
        st.markdown(f"Merged [{filenames[nA]}] + [{filenames[nB]}] on `{compare_col}`:")
        comparison = pd.merge(dfs[nA], dfs[nB], on=compare_col, suffixes=("_A", "_B"))
        st.dataframe(comparison.head(20))
        st.download_button("Download Comparison Table", comparison.to_csv(index=False), file_name="comparison.csv")

# Single table main panel
df = next((df for df in dfs if df is not None), None)
fname = next((name for name, df0 in zip(filenames, dfs) if df0 is not None), "-")
if df is not None:
    st.markdown("#### ⏩ Filter, Annotate, Download, and Map")
    filter_col = st.selectbox("Group/Filter by column", df.columns)
    unique_values = df[filter_col].dropna().unique().tolist()
    selected_values = st.multiselect("Compare Groups", unique_values, default=unique_values[:max(5, min(10, len(unique_values)))])
    filtered_df = df[df[filter_col].isin(selected_values)] if selected_values else df
    st.markdown("##### Hide Columns and Edit Table")
    hide_cols = st.multiselect("Hide columns", df.columns, default=[])
    show_df = filtered_df.drop(hide_cols, axis=1) if hide_cols else filtered_df
    edited_df = st.data_editor(show_df, use_container_width=True)
    expcol = st.expander("[Export Filtered/Edited Table]")
    expcol.download_button("Download CSV", edited_df.to_csv(index=False), file_name=f"{fname}_filtered.csv")
    expcol.download_button("Download TXT", edited_df.head(50).to_string(), file_name=f"{fname}_preview.txt")
    expcol.download_button("Download Summary as TXT", edited_df.describe(include="all").to_string(), file_name=f"{fname}_summary.txt")
    if st.button("Download Full Data Summary PDF"):
        pdfbuf = summary_to_pdf(edited_df.describe(include="all").to_string().splitlines())
        st.download_button("Download PDF Report", pdfbuf, file_name=f"{fname}_summary.pdf", mime="application/pdf")
    # Map viz
    map_lats = [c for c in show_df.columns if "lat" in c.lower()]
    map_lons = [c for c in show_df.columns if "lon" in c.lower() or "lng" in c.lower()]
    if map_lats and map_lons:
        st.markdown("#### ✨ Geospatial Interactive Map")
        m = folium.Map(location=[show_df[map_lats[0]].mean(), show_df[map_lons[0]].mean()], zoom_start=5)
        for _, row in show_df.iterrows():
            folium.CircleMarker(location=[row[map_lats[0]], row[map_lons[0]]], 
                                popup=str(row.get(filter_col, "")), radius=4, color="blue", fill=True).add_to(m)
        st_folium(m, width=700)
    # Chart Studio
    cat_cols = show_df.select_dtypes(include=['object', 'category']).columns.tolist()
    num_cols = show_df.select_dtypes(include=[np.number]).columns.tolist()
    all_cols = show_df.columns.tolist()
    st.markdown("#### 📈 Chart Studio: All Chart Types")
    chart_type = st.selectbox("Chart type", ["Line", "Bar", "Grouped Bar", "Stacked Bar", "Scatter", "Pie", "Boxplot", "Heatmap"])
    # Smart dropdowns based on chart type
    if chart_type in ["Line", "Scatter"]:
        x_options = num_cols
        y_options = num_cols
    elif chart_type in ["Bar", "Grouped Bar", "Stacked Bar"]:
        x_options = cat_cols
        y_options = num_cols
    elif chart_type == "Pie":
        x_options = cat_cols
        y_options = num_cols
    elif chart_type == "Boxplot":
        x_options = cat_cols
        y_options = num_cols
    else:  # Heatmap
        x_options = all_cols
        y_options = all_cols
    x_col = st.selectbox("X-axis", x_options, index=0 if x_options else None)
    if chart_type in ["Grouped Bar", "Stacked Bar"]:
        y_cols = st.multiselect("Y-axis (multi OK)", y_options, default=y_options[:2] if len(y_options) > 1 else y_options)
    elif chart_type == "Scatter":
        y_cols = st.multiselect("Y-axis (pick two)", y_options, default=y_options[:2] if len(y_options) > 1 else y_options)
    else:
        y_cols = st.multiselect("Y-axis (multi OK)", y_options, default=y_options[:1] if y_options else [])
    hue_col = st.selectbox("Color/Label by", cat_cols if cat_cols else all_cols, index=0 if cat_cols else 0)
    theme_bg = st.get_option('theme.backgroundColor')
    if theme_bg and theme_bg.startswith("#0"):
        plt.style.use('dark_background')
    else:
        plt.style.use('default')
    fig, ax = plt.subplots(figsize=(9, 5))
    # Guard for bad axis combinations
    error_msg = None
    if chart_type in ["Bar", "Grouped Bar", "Stacked Bar"] and (not x_col or not y_cols):
        error_msg = "For bar/grouped/stacked: choose a category X (e.g. district) and at least one numeric Y."
    elif chart_type == "Boxplot" and (not x_col or not y_cols):
        error_msg = "For boxplot: category for X and one numeric Y."
    elif chart_type == "Pie" and (not x_col or not y_cols):
        error_msg = "For pie: category for label/X and numeric for Y."
    elif chart_type == "Line" and (not x_col or not y_cols):
        error_msg = "For line, select X and Y (numeric series)."
    elif chart_type == "Scatter" and len(y_cols) < 2:
        error_msg = "For scatter, pick two Y columns (both numeric)."
    if error_msg:
        st.warning(error_msg)
    else:
        try:
            if chart_type == "Line":
                for ycol in y_cols:
                    ax.plot(show_df[x_col], show_df[ycol], label=ycol)
            elif chart_type == "Bar":
                ax.bar(show_df[x_col], show_df[y_cols[0]], label=y_cols[0])
            elif chart_type == "Grouped Bar":
                barwidth = 0.8 / max(len(y_cols), 1)
                idx = np.arange(len(show_df[x_col]))
                for j, ycol in enumerate(y_cols):
                    ax.bar(idx + j * barwidth, show_df[ycol], width=barwidth, label=ycol)
                ax.set_xticks(idx + barwidth * (len(y_cols) // 2))
                ax.set_xticklabels(show_df[x_col])
            elif chart_type == "Stacked Bar":
                idx = np.arange(len(show_df[x_col]))
                bottoms = np.zeros(len(show_df[x_col]))
                for ycol in y_cols:
                    ax.bar(idx, show_df[ycol], bottom=bottoms, label=ycol)
                    bottoms += show_df[ycol].fillna(0).to_numpy()
                ax.set_xticks(idx)
                ax.set_xticklabels(show_df[x_col])
            elif chart_type == "Pie":
                pie_data = show_df.groupby(x_col)[y_cols[0]].sum()
                ax.pie(pie_data, labels=pie_data.index, autopct="%1.1f%%")
                ax.set_ylabel("")
            elif chart_type == "Boxplot":
                data = [show_df[show_df[x_col] == cat][y_cols[0]] for cat in show_df[x_col].unique()]
                ax.boxplot(data, labels=show_df[x_col].unique())
                ax.set_xlabel(x_col)
                ax.set_ylabel(y_cols[0])
            elif chart_type == "Scatter":
                ax.scatter(show_df[y_cols[0]], show_df[y_cols[1]], c=show_df[hue_col].astype("category").cat.codes)
                ax.set_xlabel(y_cols[0])
                ax.set_ylabel(y_cols[1])
            elif chart_type == "Heatmap":
                numeric_cols = show_df.select_dtypes(include=np.number).columns
                sns.heatmap(show_df[numeric_cols].corr(), annot=True, cmap="viridis", ax=ax)
            ax.legend()
            st.pyplot(fig)
        except Exception as e:
            st.error(f"Could not make chart: {e}")
        plt.close(fig)
        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        st.download_button("Download Chart PNG", buf.getvalue(), file_name=f"{fname}_chart.png", mime="image/png")

    # LLM "Ask AnyAPI" Data Insights
    st.markdown("### 📊 Ask Your Data: AnyAPI Q&A/Insight Panel")
    data_query = st.text_area("Ask questions about this data (insights, best/worst, top N, trends, recommendations...)", key=f"qa_{fname}")
    if data_query:
        sample = show_df.head(30).to_csv(index=False)
        prompt = f"""
Here is a CSV snippet. Using only this data, answer the user's question with actionable insight—tables, rankings, bullet points or summaries. Highlight trends and surprising data for analytics!
CSV:
{sample}
User Query: {data_query}
"""
        headers = {}
        payload = {}
        if llm_provider == "Google Gemini (recommended)":
            endpoint = base_endpoint + llm_key
            payload = {"contents": [{"role": "user","parts": [{"text": prompt}]}]}
        elif llm_provider == "OpenAI ChatGPT/GPT-4":
            endpoint = base_endpoint
            payload = {"model": "gpt-4","messages":[{"role":"user","content":prompt}]}
            headers = {"Authorization": f"Bearer {llm_key}"}
        elif llm_provider == "Anthropic Claude":
            endpoint = base_endpoint
            payload = {"prompt": prompt}
            headers = {"x-api-key": llm_key}
        elif llm_provider == "Azure OpenAI":
            endpoint = base_endpoint
            payload = {"messages":[{"role":"user","content":prompt}]}
            headers = {"api-key": llm_key}
        else:
            endpoint = base_endpoint
            payload = {"prompt": prompt}
            headers = {"Authorization": f"Bearer {llm_key}"}
        try:
            resp = requests.post(endpoint, json=payload, headers=headers)
            text = None
            if resp.ok:
                try:
                    text = resp.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", None) # Gemini
                except: pass
                try:
                    text = text or resp.json()['choices'][0]['message']['content'] #OpenAI
                except: pass
                if not text: text = str(resp.json())
                st.markdown(text)
                st.session_state["log"].append({"question": data_query, "answer": text, "file": fname, "ts": str(datetime.now())})
            else:
                st.error(f"API error: {resp.status_code}\n{resp.text}")
        except Exception as e:
            st.error(f"Error in API call: {e}")

    st.download_button("Download Analysis Log (CSV)", pd.DataFrame(st.session_state["log"]).to_csv(index=False), file_name="log.csv")
    if st.button("Download Session Log as TXT"):
        txt_log = "\n=====\n".join([f"{x}" for x in st.session_state["log"]])
        st.download_button("Download Session as TXT", txt_log, file_name="session_log.txt")

st.markdown("---")
st.info("""
- Upload up to 3 CSVs. Chart X/Y based on chart type—no more errors!
- Models: Gemini, GPT, Claude, Azure, or any REST API endpoint.
- Export everything: data, summary, session, charts, and insights.
""")
