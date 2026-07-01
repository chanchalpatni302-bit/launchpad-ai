import os
from flask import Flask, render_template, request, send_file
from google import genai
from google.genai import types
from dotenv import load_dotenv
from fpdf import FPDF

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Store the latest generated report in-memory
latest_report = {"content": ""}

def generate_startup_report(idea):
    """Initializes the modern Google GenAI Client using your specific API key."""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    prompt = f"""
    Analyze the following startup idea comprehensively:
    Startup Idea: {idea}
    
    Provide the analysis structured exactly with these headers:
    1. Startup Validation Module & Viability Score
    2. SWOT Analysis Engine
    3. Market Analysis & Competitor Insights
    4. Growth Strategy Recommendation System
    """
    
    # Request generation using the standard flash model
    response = client.models.generate_content(
      model='gemini-2.5-flash',  
        contents=prompt,
    )
    return response.text

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        startup_idea = request.form.get("startup_idea")
        if startup_idea:
            try:
                report_text = generate_startup_report(startup_idea)
                latest_report["content"] = report_text
                return render_template("index.html", report=report_text, idea=startup_idea)
            except Exception as e:
                return render_template("index.html", report=f"Error running analysis: {str(e)}", idea=startup_idea)
    return render_template("index.html", report=None)

@app.route("/download-pdf")
def download_pdf():
    if not latest_report["content"]:
        return "No report data available.", 400
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Strip non-latin characters for standard FPDF formatting compatibility
    clean_text = latest_report["content"].encode('latin-1', 'ignore').decode('latin-1')
    pdf.multi_cell(0, 10, txt=clean_text)
    
    pdf_path = "startup_report.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)