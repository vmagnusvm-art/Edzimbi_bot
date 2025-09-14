import sqlite3
import json
from datetime import datetime

def init_db():
    """Initialise la base de données SQLite"""
    conn = sqlite3.connect('economic_announcements.db')
    c = conn.cursor()
    
    # Création de la table des annonces
    c.execute('''CREATE TABLE IF NOT EXISTS announcements
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  time TEXT NOT NULL,
                  country TEXT NOT NULL,
                  event TEXT NOT NULL,
                  actual TEXT,
                  forecast TEXT,
                  previous TEXT,
                  impact TEXT,
                  signal TEXT,
                  effect TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

def save_announcement(announcement):
    """Sauvegarde une annonce dans la base de données"""
    conn = sqlite3.connect('economic_announcements.db')
    c = conn.cursor()
    
    c.execute('''INSERT INTO announcements 
                 (time, country, event, actual, forecast, previous, impact, signal, effect)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
              (announcement['time'].strftime('%Y-%m-%d %H:%M:%S'),
               announcement['country'],
               announcement['event'],
               str(announcement['actual']),
               str(announcement['forecast']),
               str(announcement['previous']),
               announcement['impact'],
               announcement['signal'],
               announcement['effect']))
    
    conn.commit()
    conn.close()

def get_daily_announcements(date):
    """Récupère toutes les annonces d'une journée spécifique"""
    conn = sqlite3.connect('economic_announcements.db')
    c = conn.cursor()
    
    c.execute('''SELECT time, country, event, actual, forecast, previous, impact, signal, effect 
                 FROM announcements 
                 WHERE date(time) = ? 
                 ORDER BY time''', (date,))
    
    announcements = []
    for row in c.fetchall():
        announcements.append({
            'time': row[0],
            'country': row[1],
            'event': row[2],
            'actual': row[3],
            'forecast': row[4],
            'previous': row[5],
            'impact': row[6],
            'signal': row[7],
            'effect': row[8]
        })
    
    conn.close()
    return announcements

def get_announcement_by_time(time):
    """Vérifie si une annonce existe déjà à un moment donné"""
    conn = sqlite3.connect('economic_announcements.db')
    c = conn.cursor()
    
    time_str = time.strftime('%Y-%m-%d %H:%M:%S')
    c.execute('''SELECT COUNT(*) FROM announcements WHERE time = ?''', (time_str,))
    
    count = c.fetchone()[0]
    conn.close()
    
    return count > 0