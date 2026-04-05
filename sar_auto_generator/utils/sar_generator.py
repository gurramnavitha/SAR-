import os
from groq import Groq
from dotenv import load_dotenv
from .prompts import SAR_SYSTEM_PROMPT, SAR_GENERATION_PROMPT

def generate_sar(transaction_data, risk_evaluation):
    """
    Calls the Groq API to generate a SAR report based on transaction and risk details.
    """
    # Load env vars to get GROQ_API_KEY from the root .env
    # The app is located at sar_auto_generator/app.py, so we go up one directory to find .env if it's there
    # But python-dotenv finds it automatically if in the working directory
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")) 
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables.")

    client = Groq(api_key=api_key)

    risk_reasons_str = "; ".join(risk_evaluation['reasons']) if risk_evaluation['reasons'] else "None specific."

    # Format the prompt
    formatted_prompt = SAR_GENERATION_PROMPT.format(
        transaction_id=transaction_data.get('transaction_id', 'Unknown'),
        customer_id=transaction_data.get('customer_id', 'Unknown'),
        customer_name=transaction_data.get('customer_name', 'Unknown'),
        amount=transaction_data.get('amount', 'Unknown'),
        transaction_type=transaction_data.get('transaction_type', 'Unknown'),
        location=transaction_data.get('location', 'Unknown'),
        timestamp=transaction_data.get('timestamp', 'Unknown'),
        flag_reason=transaction_data.get('flag_reason', 'None provided'),
        risk_score=risk_evaluation.get('score', 0),
        risk_level=risk_evaluation.get('level', 'Unknown'),
        risk_reasons_str=risk_reasons_str
    )

    # Perform API Call
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SAR_SYSTEM_PROMPT},
            {"role": "user", "content": formatted_prompt}
        ],
        temperature=0.2, # Low temperature for factual, rigid compliance formatting
        max_tokens=1000
    )

    return response.choices[0].message.content.strip()

def save_sar_to_file(transaction_id, report_text):
    """Saves the generated SAR text to a file system"""
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports", "generated_reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"SAR_{transaction_id}.txt"
    filepath = os.path.join(reports_dir, filename)
    
    with open(filepath, 'w') as f:
        f.write(report_text)
        
    return filepath

from fpdf import FPDF

def generate_pdf_report(transaction_id, report_text):
    """
    Generates a professional banking-style PDF report.
    """
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports", "generated_reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    filename = f"SAR_{transaction_id}.pdf"
    filepath = os.path.join(reports_dir, filename)
    
    pdf = FPDF()
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "OFFICIAL SUSPICIOUS ACTIVITY REPORT (SAR)", ln=True, align='C')
    pdf.set_font("Arial", 'I', 10)
    pdf.cell(0, 10, f"Transaction Reference: {transaction_id}", ln=True, align='C')
    pdf.ln(10)
    
    # Body
    pdf.set_font("Arial", size=12)
    
    sections = report_text.split('\n\n')
    for section in sections:
        if ':' in section:
            title, content = section.split(':', 1)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, title.strip() + ":", ln=True)
            pdf.set_font("Arial", size=11)
            pdf.multi_cell(0, 10, content.strip())
            pdf.ln(5)
        else:
            pdf.multi_cell(0, 10, section.strip())
            pdf.ln(5)
            
    pdf.output(filepath)
    return filepath
