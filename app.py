from flask import Flask, request, render_template_string, send_file
from data_loader.data_loader import DataLoader
from qa_engine.qa_engine import QASystem
from visuals.visuals import bar_chart, production_trend_chart

app = Flask(__name__)

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <title>Samarth Data Q&A</title>
  <style>
      body { font-family: 'Segoe UI', Arial, sans-serif; margin: 25px; background: #f9f9fa;}
      .container { max-width: 800px; margin:auto; background: white; border-radius:8px; box-shadow:0 2px 4px #0003; padding: 2em;}
      h2 { color: #205080;}
      input[type="text"] { width:80%; font-size:1.1em; padding:0.5em;}
      button { font-size:1.1em; background:#2169c1; color:white; border:none; padding:0.6em 1.2em; border-radius:4px;}
      .answer-box { margin-top:1em; background:#e6f2ff; padding:1.1em; border-radius:6px; }
      ul { margin-top:0.5em;}
      li { font-size:1.05em;}
      img {margin-top:1em; max-width:100%;}
      .download { margin: 1em 0;}
    </style>
</head>
<body>
 <div class="container">
    <h2>Samarth Data Q&amp;A</h2>
    <form method="POST">
        <input name="question" type="text" placeholder="Ask your data question here (e.g. 'highest rice', 'compare rice in X and Y')" value="{{request.form.get('question','')}}">
        <button type="submit">Ask</button>
    </form>
    <div class="answer-box">
      <b>Answer:</b>
      <br>
      {{answer}}
    </div>
    {% if chart %}
      <div>
        <img src="{{url_for('download_chart', chart=chart)}}" alt="Chart">
        <div class="download">
            <a href="{{url_for('download_chart', chart=chart)}}" download>Download Chart</a>
        </div>
      </div>
    {% endif %}
    <h3>Data Source Traceability:</h3>
    <ul>
      {% for line in sources %}
        <li>{{line}}.csv</li>
      {% endfor %}
    </ul>
 </div>
</body>
</html>
"""

loader = DataLoader("data")
loader.load_all_csvs()
loader.load_rainfall()
system = QASystem(loader.dataframes)

@app.route("/", methods=["GET", "POST"])
def qa():
    answer = ""
    chart = None
    sources = list(loader.dataframes.keys())
    if request.method == "POST":
        question = request.form.get("question", "")
        result = system.search(question)
        answer = result
        # Visualization for compare/crop queries
        if "compare" in question and ("rice" in question or "maize" in question or "spice" in question):
            col = "all_seasons_production" if "rice" in question or "maize" in question else "production"
            try:
                districts = [d.strip().upper() for d in question.split("in ")[1].split(" and ")]
            except:
                districts = []
            if "rice" in question:
                df = loader.dataframes["crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"]
            elif "maize" in question:
                df = loader.dataframes["crop_maize_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"]
            else:
                df = loader.dataframes["district_wise_area_production_yield_value_spice_crops"]
            if districts:
                chart = bar_chart(df, col, districts, out_path="static/flask_bar.png")
        if "trend" in question and "in " in question:
            district = question.split("in ")[-1].strip().upper()
            df = loader.dataframes["crop_rice_area_in_hectares_production_in_tonnes_yield_in_kgs_hectare"]
            prod_cols = [c for c in df.columns if "production" in c]
            chart = production_trend_chart(df, district, prod_cols, out_path="static/flask_trend.png")
    return render_template_string(TEMPLATE, answer=answer, chart=chart, sources=sources)

@app.route("/download/<path:chart>")
def download_chart(chart):
    # Serve as an image, for <img src=...>
    return send_file(chart, as_attachment=False)

if __name__ == "__main__":
    app.run(debug=True)
