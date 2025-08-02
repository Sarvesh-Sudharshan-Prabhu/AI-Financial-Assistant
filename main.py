from flask import Flask, render_template, request, session, redirect, url_for
import os
import pandas as pd
import google.generativeai as genai
import uuid
import logging
import matplotlib.pyplot as plt
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "super-secret-key"
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB

# Configure logging
logging.basicConfig(filename='server.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

# Gemini API setup
api_key = os.getenv('GEMINI_API_KEY', 'AIzaSyBaTrglmcumtaToJk4kA-DnE4t7iw9HGn8')
genai.configure(api_key=api_key)
model = genai.GenerativeModel(model_name='gemini-1.5-pro')

ALLOWED_EXTENSIONS = {'xls', 'xlsx'}

data_cache = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def summarize_excel(df):
    if df.shape[0] > 10:
        summary = f"The spreadsheet has {df.shape[0]} rows and {df.shape[1]} columns.\n"
        summary += "Columns: " + ", ".join(str(col) for col in df.columns) + "\n"
        summary += "Summary Statistics:\n" + df.describe(include='all').fillna("").to_string()
    else:
        summary = f"Here is the data:\n{df.to_string(index=False)}"
    return summary

def compute_ratios(df):
    try:
        if 'Revenue' in df.columns and 'Net Income' in df.columns:
            df['Profit Margin (%)'] = (df['Net Income'] / df['Revenue']) * 100
            return "\n📊 Profit Margin (%) added."
    except Exception as e:
        logging.warning(f"Ratio calculation failed: {e}")
    return ""

def detect_sales_trend(df):
    if 'Date' in df.columns and 'Sales' in df.columns:
        df_sorted = df.sort_values('Date')
        df_sorted['MoM Change (%)'] = df_sorted['Sales'].pct_change() * 100
        avg_growth = df_sorted['MoM Change (%)'].mean()
        return f"\n🧮 On average, sales changed {avg_growth:.2f}% month-over-month."
    return ""

def generate_sales_chart(df, output_path="static/chart.png"):
    try:
        if 'Date' in df.columns and 'Sales' in df.columns:
            os.makedirs('static', exist_ok=True)
            df_sorted = df.sort_values('Date')
            plt.figure(figsize=(8, 4))
            plt.plot(df_sorted['Date'], df_sorted['Sales'], marker='o')
            plt.title("Sales Trend")
            plt.xlabel("Date")
            plt.ylabel("Sales")
            plt.tight_layout()
            plt.savefig(output_path)
            plt.close()
            return output_path
    except Exception as e:
        logging.warning(f"Chart generation failed: {e}")
    return None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "GET":
        return redirect(url_for('home'))
    excel_file = request.files.get("excel_file")
    user_question = request.form.get("user_question")
    sheet_name = request.form.get("sheet_name")

    if not excel_file or not user_question:
        return "❌ Error: Missing file or question."

    if not allowed_file(excel_file.filename):
        return "❌ Error: Unsupported file type. Only .xls and .xlsx allowed."

    filename = secure_filename(excel_file.filename)
    mime_type = excel_file.mimetype

    if not (mime_type in ['application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet']):
        return "❌ Error: Uploaded file does not appear to be a valid Excel file."

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    file_id = str(uuid.uuid4())
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file_id + "_" + filename)
    excel_file.save(filepath)

    try:
        try:
            excel_data = pd.ExcelFile(filepath, engine='openpyxl')
        except:
            try:
                excel_data = pd.ExcelFile(filepath, engine='xlrd')
            except:
                excel_data = pd.ExcelFile(filepath)

        available_sheets = excel_data.sheet_names
        sheet = sheet_name if sheet_name and sheet_name in available_sheets else available_sheets[0]

        try:
            df = pd.read_excel(filepath, sheet_name=sheet, engine='openpyxl')
        except:
            try:
                df = pd.read_excel(filepath, sheet_name=sheet, engine='xlrd')
            except:
                df = pd.read_excel(filepath, sheet_name=sheet)

        if df.empty:
            return "❌ Error: The Excel file appears to be empty or the selected sheet has no data."

        ratio_note = compute_ratios(df)
        trend_note = detect_sales_trend(df)
        chart_url = generate_sales_chart(df)
        data_cache[file_id] = df
        session['file_id'] = file_id
        session['filename'] = filename
        session['sheet'] = sheet
        preview_html = df.head().to_html(classes="table table-striped", border=0)
        summary = summarize_excel(df) + ratio_note + trend_note
    except Exception as e:
        logging.error(f"Failed to read Excel file: {str(e)}")
        return f"❌ Sorry, I couldn't read that file. Error: {str(e)}. Please check the format and ensure it's a valid Excel file."

    prompt = f"""You are a helpful financial assistant. Based on the uploaded spreadsheet:

{summary}

The user asks: "{user_question}"

Please answer using only the data above."""

    try:
        logging.info(f"Prompt sent to Gemini: {user_question}")
        response = model.generate_content(prompt)
        ai_answer = response.text.replace('**', '').replace('*', '').replace('##', '').replace('#', '')
    except Exception as e:
        logging.error(f"Gemini API failure: {str(e)}")
        ai_answer = "❌ The AI service is currently unavailable, please try again later."
        chart_url = None

    return render_template("result.html",
                           filename=filename,
                           question=user_question,
                           table=preview_html,
                           ai_answer=ai_answer,
                           chart_url=chart_url)

@app.route("/ask", methods=["GET", "POST"])
def ask():
    if request.method == "GET":
        return redirect(url_for('home'))
    user_question = request.form.get("follow_up_question")
    file_id = session.get('file_id')
    filename = session.get('filename')

    if not file_id or file_id not in data_cache:
        return redirect(url_for('home'))

    df = data_cache[file_id]
    summary = summarize_excel(df)
    preview_html = df.head().to_html(classes="table table-striped", border=0)
    chart_url = generate_sales_chart(df)

    prompt = f"""You are a helpful financial assistant. Based on the uploaded spreadsheet:

{summary}

The user asks: "{user_question}"

Please answer using only the data above."""

    try:
        logging.info(f"Follow-up prompt: {user_question}")
        response = model.generate_content(prompt)
        ai_answer = response.text.replace('**', '').replace('*', '').replace('##', '').replace('#', '')
    except Exception as e:
        logging.error(f"Gemini API failure (follow-up): {str(e)}")
        ai_answer = "❌ The AI service is currently unavailable, please try again later."
        chart_url = None

    return render_template("result.html",
                           filename=filename,
                           question=user_question,
                           table=preview_html,
                           ai_answer=ai_answer,
                           chart_url=chart_url)

@app.route("/preview")
def preview():
    file_id = session.get('file_id')
    if not file_id or file_id not in data_cache:
        return redirect(url_for('home'))
    df = data_cache[file_id]
    preview_html = df.head().to_html(classes="table table-striped", border=0)
    return render_template("preview.html", table=preview_html)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
