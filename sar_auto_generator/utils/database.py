import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sar_database.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT UNIQUE,
            customer_id TEXT,
            customer_name TEXT,
            amount REAL,
            transaction_type TEXT,
            location TEXT,
            timestamp TEXT,
            flag_reason TEXT,
            risk_score INTEGER,
            risk_level TEXT
        )
    ''')
    
    # Create reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT,
            report_text TEXT,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
        )
    ''')
    conn.commit()
    conn.close()

def save_transaction(tx_data, risk_score, risk_level):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO transactions (
            transaction_id, customer_id, customer_name, amount, 
            transaction_type, location, timestamp, flag_reason, 
            risk_score, risk_level
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        tx_data['transaction_id'], tx_data['customer_id'], tx_data['customer_name'], 
        tx_data['amount'], tx_data['transaction_type'], tx_data['location'], 
        tx_data['timestamp'], tx_data['flag_reason'], risk_score, risk_level
    ))
    conn.commit()
    conn.close()

def save_report(transaction_id, report_text):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO reports (transaction_id, report_text)
        VALUES (?, ?)
    ''', (transaction_id, report_text))
    conn.commit()
    conn.close()

def get_report_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.generated_at, t.transaction_id, t.customer_name, t.risk_level, r.report_text
        FROM reports r
        JOIN transactions t ON r.transaction_id = t.transaction_id
        ORDER BY r.generated_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_transaction_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT risk_level, COUNT(*) FROM transactions GROUP BY risk_level')
    stats = cursor.fetchall()
    conn.close()
    return stats

def get_transaction_stats_by_type():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT transaction_type, COUNT(*) FROM transactions GROUP BY transaction_type')
    stats = cursor.fetchall()
    conn.close()
    return stats

def get_recent_risk_timeline():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT substr(timestamp, 1, 10) as date, risk_level, COUNT(*)
        FROM transactions 
        GROUP BY date, risk_level
        ORDER BY date ASC
    ''')
    stats = cursor.fetchall()
    conn.close()
    return stats
