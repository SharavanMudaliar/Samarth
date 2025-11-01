# Universal Data Insight Suite

A flexible and robust dashboard for data analysis and reporting on CSV files, powered by Streamlit and language models (LLMs) such as Gemini, ChatGPT, Claude, Azure, or custom APIs.

## Features

- Upload and compare up to 3 CSV datasets (with preview, filtering, and table comparison)
- Create line, bar, grouped bar, stacked bar, boxplot, scatter, pie, and heatmap charts with adaptive column pickers
- Descriptive statistics, group summaries, and one-click data filtering
- Geospatial mapping for datasets with latitude and longitude columns
- Ask questions about your data in plain English; get tables, summaries, lists, and trends (choose Gemini, GPT-4, Claude, Azure, or any REST endpoint)
- Clean, edit, hide columns, export filtered/exported data, download session insights as CSV, TXT, or PDF

## Requirements

- Python 3.8+
- Install dependencies:
pip install streamlit pandas matplotlib seaborn requests fpdf streamlit-folium folium numpy

text

## Getting Started

1. Place your CSV files in a `/data` folder (or upload via the interface).
2. Save the app code as `app.py`.
3. In a terminal in this directory, run:

streamlit run app.py
4. Open your browser at [http://localhost:8501](http://localhost:8501).

## Web Deployment

- Deploy for public access on [Streamlit Community Cloud](https://share.streamlit.io) or any cloud/VPS running Python.
- For Streamlit Cloud, add a `requirements.txt` with the packages listed above.
- Make sure to protect keys for public users.

## Supported LLMs and API Integration

Can be used out-of-the-box with these providers (set via dropdown):

| Provider             | Endpoint example                                            | API Key Location      |
|----------------------|------------------------------------------------------------|----------------------|
| Google Gemini        | generativelanguage.googleapis.com/v1beta/models/gemini-2.0-pro:generateContent | in URL key= param    |
| OpenAI ChatGPT/GPT-4 | api.openai.com/v1/chat/completions                         | Authorization header |
| Anthropic Claude     | api.anthropic.com/v1/messages                              | x-api-key header     |
| Azure OpenAI         | your Azure OpenAI endpoint                                 | api-key header       |
| Custom               | Any REST endpoint                                          | As required          |

Paste your key in the sidebar and the app will handle request formatting automatically.

## Charting Usage

- Line and scatter: numeric for X and Y axes
- Bar, grouped, stacked: X categorical, one/multiple numeric Y
- Pie: X categorical label, Y numeric
- Boxplot: X category, Y numeric
- Heatmap: auto with all numeric columns

The app will restrict X/Y options to only valid selections.

## Data Privacy

- Data does not leave your machine unless you use an external LLM API.
- API keys are only used within your Streamlit session and are not shared with others.

## Author & License

Author: Sharavan Mudaliar

## Acknowledgements

- Streamlit
- Matplotlib, Pandas, Seaborn, Folium
- Google Gemini, Anthropic Claude, OpenAI, Azure OpenAI

For contributions or support, contact [mudaliarsharavan@gmail.com].