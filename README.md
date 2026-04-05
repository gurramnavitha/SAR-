# SAR Intelligence Platform Documentation

This document provide a comprehensive overview of the **Automated Suspicious Activity Report (SAR) Generator**, a production-ready application built for banking and AML (Anti-Money Laundering) compliance simulation.

---

## 📅 Project Overview
The **SAR Intelligence Platform** is a web-based dashboard designed to ingest flagged banking transactions, apply a rule-based risk evaluation, and automatically generate professional, compliance-grade SAR reports using the **Groq LLM API**.

### Key Features:
- **Real-Time Risk Scoring**: Automated assessment (0-100) of transactions based on typical laundering indicators (high amounts, round figures, suspicious locations).
- **AI-Driven SAR Generation**: Creates formal documentation via `llama-3.3-70b-versatile` ensuring a professional banking tone.
- **Interactive Analytics**: Real-time monitoring of risk level distributions and transaction trends using **Plotly**.
- **Multi-Format Export**: One-click download of reports in **Official PDF** and **Raw Text (.txt)** formats.
- **Reporting History**: Permanent database logging (SQLite) of all flagged alerts and generated reports.

---

## 🛠️ Technology Stack
- **Frontend**: Streamlit (Python) with Custom CSS
- **Visualization**: Plotly Express & Graph Objects
- **LLM Engine**: Groq API (`llama-3.3-70b-versatile`)
- **Data Persistence**: SQLite (local storage)
- **PDF Generation**: fpdf2
- **Environment**: Python 3.8+, python-dotenv

---

## 📂 Project Architecture & Folder Structure

```text
sar_auto_generator/
│
├── app.py                # Main Streamlit entrance and UI logic
├── requirements.txt      # Project dependencies
├── .env                  # Environment Variables (Groq API Key)
│
├── utils/                # Functional Modular Utilities
│   ├── database.py       # SQLite schema and data persistence queries
│   ├── risk_engine.py    # Rule-based logic for risk scoring (0-100)
│   ├── prompts.py        # LLM system & user prompt templates
│   ├── sar_generator.py  # Groq API integration and PDF/TXT writer
│
├── data/                 # Data storage
│   ├── sample_transactions.csv  # Template for batch uploads
│   └── sar_database.db   # Auto-generated SQLite Database
│
└── reports/              # Artifact repository
    └── generated_reports/ # Final storage for PDF/TXT reports
```

---

## ⚙️ Core Modules

### 1. Risk Evaluation Engine (`utils/risk_engine.py`)
Applies a specialized scoring rubric for detecting suspicious laundering patterns:
- **High Amount**: Thresholds at >100k (20 pts) and >500k (40 pts).
- **Round Amounts**: Detection of 'perfect' increments (e.g., ₹50,000) which may indicate smurfing/structuring.
- **Activity Profile**: Sudden spikes in frequency or activity on dormant accounts (triggered by original detection flag).
- **Geography**: Flags mismatches in reported origin vs. historical data.

### 2. AI Intelligence (`utils/sar_generator.py`)
Uses the latest **Groq Llama 3 models** to transition raw transaction data into investigative narratives. The prompt logic strictly structures reports into:
- **Summary**: Concise description of the alert trigger.
- **Risk Reasoning**: Detailed compliance-based explanation of the laundering risk.
- **Recommended Action**: Clear, actionable investigative steps (e.g., Hold Transaction, Request Source of Wealth).

### 3. Data Persistence (`utils/database.py`)
Utilizes Local SQLite to ensure persistence across sessions.
- **`transactions` table**: Stores every flagged alert, its score, and metadata.
- **`reports` table**: Links generated SAR text to specific transaction records with timestamps.

---

## 🚀 Setup & Installation

### 1. Prerequisites
- Python 3.8+ installed.
- Valid **Groq API Key** in a `.env` file at the root.

### 2. Installation
Open a terminal in the project directory and run:
```bash
cd sar_auto_generator
pip install -r requirements.txt
```

### 3. Execution
Start the dashboard server:
```bash
streamlit run app.py
```

---

## 📖 Usage Guide

### Dashboard & Analytics
The landing page provides high-level metrics (Total Alerts, High Risk Count) and interactive trend lines. Use these charts to identify volume spikes in suspicious activity types.

### Generating a Report
1.  **Manual Entry**: Use the "New Generation" sidebar and fill out the compliance form.
2.  **Analyze**: Push "Start Intelligent Analysis" to see the score and level calculated by the risk engine.
3.  **Generate**: Click the primary action button to call the AI.
4.  **Download**: Once generated, pushes the **Download Official PDF** button to receive the final documented report.

### Reviewing History
Navigate to the "Report History" tab to expand past SARs, read the archived AI findings, and review detection timestamps directly from the database.
