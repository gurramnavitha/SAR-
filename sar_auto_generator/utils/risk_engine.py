def evaluate_risk(transaction_data):
    """
    Evaluates transaction data against rule-based criteria and assigns a risk score 
    and level.
    Returns:
        dict: {'score': int (0-100), 'level': str, 'reasons': list[str]}
    """
    score = 0
    reasons = []

    amount = float(transaction_data.get('amount', 0))
    tx_type = transaction_data.get('transaction_type', '').lower()
    flag_reason = transaction_data.get('flag_reason', '').lower()
    location = transaction_data.get('location', '').lower()
    
    # Rule 1: High amount
    if amount > 500000:
        score += 40
        reasons.append("Unusually high transaction amount (>500k).")
    elif amount > 100000:
        score += 20
        reasons.append("Significant transaction amount (>100k).")
        
    # Rule 2: Round amounts (smurfing/structuring indicators)
    if amount % 10000 == 0 and amount >= 50000:
        score += 15
        reasons.append("Suspiciously round amount.")

    # Rule 3: Cash deposits
    if "cash deposit" in tx_type:
        score += 25
        reasons.append("High cash deposit activity.")

    # Rule 4: Analyzing initial flagged reason text
    if "frequent" in flag_reason or "multiple" in flag_reason:
        score += 30
        reasons.append("High frequency of transactions in a short period.")
    if "location anomaly" in flag_reason or "mismatch" in flag_reason:
        score += 25
        reasons.append("Location anomaly detected.")
    if "dormant" in flag_reason:
        score += 35
        reasons.append("Sudden activity on a historically dormant account.")

    # Cap score at 100
    score = min(score, 100)

    # Determine Level
    if score >= 75:
        level = "High"
    elif score >= 40:
        level = "Medium"
    else:
        level = "Low"

    return {
        "score": score,
        "level": level,
        "reasons": reasons
    }
