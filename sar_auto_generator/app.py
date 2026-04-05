import streamlit as st
import pandas as pd
import os
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Check if we need to load dotenv manually for Streamlit context
from dotenv import load_dotenv

# Ensure database and utils are accessible
from utils.database import (
    init_db, save_transaction, save_report, get_report_history, 
    get_transaction_stats, get_transaction_stats_by_type, get_recent_risk_timeline
)
from utils.risk_engine import evaluate_risk
from utils.sar_generator import generate_sar, save_sar_to_file, generate_pdf_report

# Initialize Database
init_db()

# Load env variables
if not os.getenv("GROQ_API_KEY"):
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
    
st.set_page_config(page_title="SAR Intelligence Platform", page_icon="🛡️", layout="wide")

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: bold;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border: 1px solid #e1e4e8;
    }
    .status-high { border-left: 5px solid #ff4b4b; }
    .status-medium { border-left: 5px solid #ffa421; }
    .status-low { border-left: 5px solid #28a745; }
    </style>
""", unsafe_allow_html=True)

st.sidebar.title("🛡️ SAR Platform")
st.sidebar.image("https://img.icons8.com/isometric/512/bank--v2.png", width=150)
app_mode = st.sidebar.radio("Navigation", ["Dashboard & Analytics", "New Generation", "Report History"])

def show_sar_result(transaction_data):
    st.markdown("### 📊 AI Risk Analysis")
    
    evaluation = evaluate_risk(transaction_data)
    
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.markdown(f'<div class="metric-card status-{evaluation["level"].lower()}">', unsafe_allow_html=True)
        st.metric("Risk Score", f"{evaluation['score']}/100")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with c2:
        st.markdown(f'<div class="metric-card status-{evaluation["level"].lower()}">', unsafe_allow_html=True)
        st.metric("Risk Level", evaluation['level'])
        st.markdown('</div>', unsafe_allow_html=True)

    with c3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("Customer Name", transaction_data['customer_name'])
        st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    if st.button("🚀 Generate Official SAR Report", type="primary", key=transaction_data['transaction_id']):
        with st.spinner("AI is generating professional compliance documentation..."):
            try:
                save_transaction(transaction_data, evaluation['score'], evaluation['level'])
                report_text = generate_sar(transaction_data, evaluation)
                save_report(transaction_data['transaction_id'], report_text)
                
                # Generate both TXT and PDF
                txt_path = save_sar_to_file(transaction_data['transaction_id'], report_text)
                pdf_path = generate_pdf_report(transaction_data['transaction_id'], report_text)
                
                st.success("✅ SAR Generated & Recorded Successfully!")
                
                st.text_area("Report Preview", value=report_text, height=250)
                
                db_col1, db_col2 = st.columns(2)
                with db_col1:
                    with open(pdf_path, "rb") as file:
                        st.download_button(
                            label="📄 Download Official PDF",
                            data=file,
                            file_name=f"SAR_{transaction_data['transaction_id']}.pdf",
                            mime="application/pdf",
                        )
                with db_col2:
                    with open(txt_path, "rb") as file:
                        st.download_button(
                            label="📜 Download Raw text",
                            data=file,
                            file_name=f"SAR_{transaction_data['transaction_id']}.txt",
                            mime="text/plain",
                        )
            except Exception as e:
                st.error(f"Error: {str(e)}")

if app_mode == "Dashboard & Analytics":
    st.title("🛡️ Banking Compliance Intelligence Dashboard")
    st.write("Real-time monitoring of flagged transactions and suspicious patterns.")
    
    stats = get_transaction_stats()
    
    if stats:
        # Top Metrics
        m1, m2, m3 = st.columns(3)
        total_txn = sum(row[1] for row in stats)
        high_risk_count = next((row[1] for row in stats if row[0] == 'High'), 0)
        m1.metric("Total Flagged", total_txn)
        m2.metric("High Risk Detected", high_risk_count, delta=f"{high_risk_count}", delta_color="inverse")
        m3.metric("System Health", "Optimal")
        
        st.divider()
        
        # Graphs row 1
        g1, g2 = st.columns(2)
        
        with g1:
            st.subheader("Risk Level Distribution")
            df_risk = pd.DataFrame(stats, columns=['Level', 'Count'])
            fig_risk = px.pie(df_risk, values='Count', names='Level', hole=0.4,
                             color='Level', color_discrete_map={'High':'#ff4b4b', 'Medium':'#ffa421', 'Low':'#28a745'})
            st.plotly_chart(fig_risk, use_container_width=True)
            
        with g2:
            st.subheader("Transaction Type Distribution")
            stats_type = get_transaction_stats_by_type()
            df_type = pd.DataFrame(stats_type, columns=['Type', 'Count'])
            fig_type = px.bar(df_type, x='Type', y='Count', title="Alerts by Transaction Type", color='Type')
            st.plotly_chart(fig_type, use_container_width=True)
            
        # Chart row 2 - Line chart
        st.subheader("Suspicious Patterns Intelligence Timeline")
        timeline_stats = get_recent_risk_timeline()
        if timeline_stats:
            df_line = pd.DataFrame(timeline_stats, columns=['Date', 'Risk', 'Count'])
            fig_line = px.line(df_line, x='Date', y='Count', color='Risk', 
                            title="Flagged Transactions Trend", markers=True)
            st.plotly_chart(fig_line, use_container_width=True)
            
    else:
        st.info("No monitoring data available. Start by generating reports!")

elif app_mode == "New Generation":
    st.title("Generate New Suspicious Activity Report")
    st.write("Provide transaction data via upload or manual input to trigger automated risk evaluation.")

    tab1, tab2 = st.tabs(["📁 Batch File Upload", "✏️ Manual Form Entry"])
    
    with tab1:
        uploaded_file = st.file_uploader("Upload Transactions CSV", type=["csv"])
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            st.dataframe(df.style.highlight_max(axis=0))
            
            row_index = st.selectbox("Identify Transaction for Analysis", df.index, 
                                     format_func=lambda x: f"{df.loc[x, 'transaction_id']} | {df.loc[x, 'customer_name']} | ₹{df.loc[x, 'amount']}")
            
            if st.button("🚀 Analyze Transaction"):
                selected_data = df.loc[row_index].to_dict()
                show_sar_result(selected_data)

    with tab2:
        with st.form("manual_entry_form"):
            st.markdown("##### Customer & Transaction Intelligence")
            c1, c2 = st.columns(2)
            with c1:
                t_id = st.text_input("Transaction Reference ID", f"TXN-{datetime.now().strftime('%M%S')}")
                c_id = st.text_input("Customer ID", "CUST-")
                c_name = st.text_input("Full Name")
                amount = st.number_input("Transaction Volume (₹)", min_value=0.0)
            with c2:
                t_type = st.selectbox("Type", ["Cash Deposit", "Wire Transfer", "Online Transfer", "Credit Card", "Crypto Outflow"])
                location = st.text_input("Reported Origin Location")
                timestamp = st.text_input("Execution Timestamp", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                flag_reason = st.text_area("System Detection Reason", "Sudden high-value deposit")
                
            submitted = st.form_submit_button("Start Intelligent Analysis")
            if submitted:
                st.session_state.manual_data = {
                    "transaction_id": t_id,
                    "customer_id": c_id,
                    "customer_name": c_name,
                    "amount": amount,
                    "transaction_type": t_type,
                    "location": location,
                    "timestamp": timestamp,
                    "flag_reason": flag_reason
                }
        
        if "manual_data" in st.session_state:
            show_sar_result(st.session_state.manual_data)

elif app_mode == "Report History":
    st.title("Official SAR Record Repository")
    st.write("Access history of all generated compliance reports and past detection cycles.")
    
    history = get_report_history()
    
    if history:
        for idx, row in enumerate(history):
            gen_time, t_id, c_name, r_level, text = row
            status_color = "#ff4b4b" if r_level == 'High' else "#ffa421" if r_level == 'Medium' else "#28a745"
            with st.expander(f"📌 {idx+1}. {t_id} | {c_name} | {gen_time}"):
                st.markdown(f"**Risk Level:** <span style='color:{status_color}; font-weight:bold;'>{r_level}</span>", unsafe_allow_html=True)
                st.text_area("Report Content", text, height=200, key=f"hist_{idx}")
                
    else:
        st.info("No archived records found.")


