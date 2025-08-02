
# Ask Your Spreadsheet – AI-Powered Excel Analyzer

## 📌 What the App Does

**Ask Your Spreadsheet** (branded in UI as **ModelMind AI**) is a web application that allows users to upload Excel financial models and ask natural language questions about the data. It uses Google's Gemini AI model to interpret spreadsheets, answer queries, and even generate visual sales trends.

This tool is designed for analysts, students, and business users who want insights from their Excel data without writing formulas or code. Users can ask questions like:

- *"What is the profit margin in Q3?"*
- *"How much did sales grow month-over-month?"*
- *"Why did net income drop in 2022?"*

The app provides AI-generated summaries, computed ratios, visual sales trend charts, and natural language answers—all in one workflow.

---

## 💻 Technologies Used

- **Python (Flask)** – Web framework
- **Pandas** – Excel data processing
- **Google Gemini API** – AI-powered natural language generation
- **Matplotlib** – Chart generation
- **HTML + CSS** – Frontend UI (fully responsive, styled with Inter and Poppins fonts)
- **Replit (optional)** – For browser-based hosting during development
- **.env** – Environment variable setup for Gemini API key

---

## 🚀 How to Install and Run Locally

1. **Clone the repository**:

   ```bash
   git clone <your-repo-url>
   cd <your-repo-folder>
   ```

2. **Create a virtual environment (optional but recommended)**:

   ```bash
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install the requirements**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:

   Create a `.env` file in the root folder with the following line:

   ```
   GEMINI_API_KEY=your_api_key_here
   ```

   *(Replace `your_api_key_here` with your actual Gemini API key from Google.)*

5. **Run the app**:

   ```bash
   python main.py
   ```

6. **Access in your browser**:

   Visit `http://localhost:5000` to upload an Excel file and begin interacting with your data.

---

## 💬 Sample Questions You Can Ask

- "What is the total expense for 2023?"
- "How has revenue changed over time?"
- "What is the average profit margin?"
- "Which quarter had the highest sales?"
- "Did net income increase or decrease in 2022?"

---

## 👨‍💻 My Contributions

This individual milestone reflects my direct contributions to the project:

- **Full-stack integration** of frontend (HTML/CSS) with Flask backend
- Designed the UI/UX for `index.html` and `result.html` with modern CSS
- Integrated **Gemini API** for real-time AI answers based on spreadsheet summaries
- Implemented spreadsheet upload handling, validation, and parsing using **Pandas**
- Developed utility functions:
  - `summarize_excel()` – for AI-friendly summaries
  - `compute_ratios()` – to add Profit Margin (%)
  - `detect_sales_trend()` – to identify sales growth
  - `generate_sales_chart()` – to visualize trends
- Enabled **interactive follow-up questions** without re-uploading the file
- Logged key actions using Python's `logging` for debugging
- Deployed the app in Replit for testing/demo purposes

---

## 📁 File Structure

```
📦 project/
├── main.py                 # Flask app
├── templates/
│   ├── index.html          # Upload + Question UI
│   └── result.html         # Result page with table, AI answer, and chart
├── static/
│   └── chart.png           # Sales chart (generated at runtime)
├── uploads/                # Uploaded Excel files (temporary)
├── .env                    # API key (not committed)
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## 🧠 AI-Powered, Human-Friendly

This project bridges spreadsheets and natural language, making financial data more accessible. With one upload, users can interact conversationally with their data—just like talking to a smart assistant.
