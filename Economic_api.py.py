import requests
import pandas as pd
from datetime import datetime
import pytz
from config import ECONOMIC_API_KEY, ECONOMIC_API_URL, TIMEZONE

timezone = pytz.timezone(TIMEZONE)

def fetch_economic_events():
    """Récupère les événements économiques du jour"""
    try:
        today = datetime.now(timezone).strftime("%Y-%m-%d")
        
        params = {
            "api_token": ECONOMIC_API_KEY,
            "fmt": "json",
            "from": today,
            "to": today
        }
        
        response = requests.get(ECONOMIC_API_URL, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Conversion en DataFrame
        df = pd.DataFrame(data)
        
        if not df.empty:
            # Filtrer les événements avec impact élevé et moyen
            df = df[df['importance'].isin([1, 2])]  # 1=High, 2=Medium
            
            # Formater les colonnes
            df = df[['date', 'country', 'event', 'actual', 'forecast', 'previous', 'importance']]
            df['impact'] = df['importance'].map({1: 'High', 2: 'Medium', 3: 'Low'})
            df.drop('importance', axis=1, inplace=True)
            
            # Convertir le temps en heure locale
            df['time'] = pd.to_datetime(df['date']).dt.tz_convert(timezone)
            df.drop('date', axis=1, inplace=True)
            
        return df
        
    except Exception as e:
        print(f"Erreur lors de la récupération des événements: {e}")
        return pd.DataFrame()