import sqlite3
from datetime import datetime

DB_NAME = "threats.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            time_of_day INTEGER,
            group_size INTEGER,
            movement_speed REAL,
            crossing_frequency INTEGER,
            weather_condition TEXT,
            location_zone TEXT,
            carrying_equipment INTEGER,
            prior_incidents INTEGER,
            threat_label TEXT,
            confidence REAL
        )
    ''')
    conn.commit()
    conn.close()

def save_prediction(inputs, threat_label, confidence):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO predictions (
            timestamp, time_of_day, group_size, movement_speed,
            crossing_frequency, weather_condition, location_zone,
            carrying_equipment, prior_incidents, threat_label, confidence
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?)
    ''', (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        inputs['time_of_day'], inputs['group_size'],
        inputs['movement_speed'], inputs['crossing_frequency'],
        inputs['weather_condition'], inputs['location_zone'],
        inputs['carrying_equipment'], inputs['prior_incidents'],
        threat_label, confidence
    ))
    conn.commit()
    conn.close()

def get_all_predictions():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Selecting columns in the exact order your app.py expects
    c.execute("SELECT * FROM predictions ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_last_5():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # We return the full row so the AI can have full context
    c.execute("SELECT * FROM predictions ORDER BY id DESC LIMIT 5")
    rows = c.fetchall()
    conn.close()
    return rows

def get_stats():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 1. Overall counts for metrics
    c.execute("SELECT threat_label, COUNT(*) FROM predictions GROUP BY threat_label")
    stats = dict(c.fetchall())
    
    # 2. Zone-wise data for Bar Chart
    c.execute("SELECT location_zone, threat_label, COUNT(*) FROM predictions GROUP BY location_zone, threat_label")
    zone_data = c.fetchall()
    
    # 3. Time-wise data for Line Chart
    c.execute("SELECT time_of_day, threat_label, COUNT(*) FROM predictions GROUP BY time_of_day, threat_label")
    time_data = c.fetchall()
    
    conn.close()
    return stats, zone_data, time_data

def delete_prediction(record_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM predictions WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()

def update_threat_label(record_id, new_label):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("UPDATE predictions SET threat_label = ? WHERE id = ?",
              (new_label, record_id))
    conn.commit()
    conn.close()