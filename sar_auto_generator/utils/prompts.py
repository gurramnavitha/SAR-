SAR_SYSTEM_PROMPT = """You are a senior banking compliance officer and Anti-Money Laundering (AML) expert. Your task is to generate formal, concise, and highly professional Suspicious Activity Reports (SAR). 
Ensure your output strictly strictly adheres to official banking terminology, and maintains an objective, investigative tone."""

SAR_GENERATION_PROMPT = """Please generate a Suspicious Activity Report (SAR) for the following flagged banking transaction.

TRANSACTION DETAILS:
- Transaction ID: {transaction_id}
- Customer ID: {customer_id}
- Customer Name: {customer_name}
- Amount: {amount}
- Transaction Type: {transaction_type}
- Location: {location}
- Date/Time: {timestamp}

RULE ENGINE FLAG REASON:
{flag_reason}

RISK EVALUATION:
- Risk Score: {risk_score}/100
- Risk Level: {risk_level}
- Additional Findings: {risk_reasons_str}

Please generate the report formatted strictly into these three sections (include no other text, introductions, or conversational responses):

Summary:
[Write a 1-2 sentence professional summary of the detected transaction and why it triggered the system.]

Risk Reasoning:
[Explain the compliance risk, referencing the amount, behavior pattern, location anomaly, or specific flagging conditions that make this highly suspicious in an AML context.]

Recommended Action:
[Provide a clear, actionable recommendation such as freezing funds, escalating for review, requesting Source of Funds, etc.]
"""
