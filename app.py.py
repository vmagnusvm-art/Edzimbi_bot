import os
import logging
import asyncio
from datetime import datetime, timedelta
import pytz
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, ContextTypes
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pandas as pd
import requests
from database import init_db, save_announcement, get_daily_announcements
from economic_api import fetch_economic_events
from config import TELEGRAM_BOT_TOKEN, TIMEZONE

# Configuration du logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialisation du bot Telegram
application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
bot = Bot(token=TELEGRAM_BOT_TOKEN)

# Timezone
timezone = pytz.timezone(TIMEZONE)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande start pour le bot Telegram"""
    await update.message.reply_text(
        "🤖 Bonjour! Je suis votre assistant de suivi des annonces économiques.\n\n"
        "Je vous enverrai:\n"
        "• Un résumé quotidien à 6h\n"
        "• Des alertes 10min avant chaque annonce importante\n"
        "• Les résultats des annonces avec leur impact sur XAUUSD\n"
        "• Un récapitulatif à 19h\n\n"
        "Restez informé des mouvements du marché!"
    )

async def send_message(chat_id, text):
    """Envoyer un message via le bot Telegram"""
    try:
        await bot.send_message(chat_id=chat_id, text=text, parse_mode='HTML')
    except Exception as e:
        logger.error(f"Erreur d'envoi de message: {e}")

async def morning_summary(context: ContextTypes.DEFAULT_TYPE):
    """Résumé matinal des annonces du jour"""
    logger.info("Préparation du résumé matinal")
    
    # Récupérer les événements du jour
    events = fetch_economic_events()
    
    if not events.empty:
        message = "📅 <b>RÉSUMÉ MATINAL DES ANNONCES ÉCONOMIQUES</b>\n\n"
        message += "Voici les annonces à impact moyen et fort prévues aujourd'hui:\n\n"
        
        for _, event in events.iterrows():
            event_time = event['time'].strftime('%H:%M')
            message += f"• <b>{event_time}</b> - {event['country']} - {event['event']} (Impact: {event['impact']})\n"
        
        message += "\n⚠️ <i>Restez alerté pour les actualisations</i>"
    else:
        message = "📅 <b>AUCUNE ANNONCE IMPORTANTE AUJOURD'HUI</b>\n\n"
        message += "Aucune annonce économique à impact moyen ou fort n'est prévue aujourd'hui."
    
    # Envoyer à tous les utilisateurs (dans un cas réel, il faudrait gérer une base de données utilisateurs)
    await send_message(context.job.chat_id, message)

async def evening_recap(context: ContextTypes.DEFAULT_TYPE):
    """Récapitulatif du soir des annonces publiées"""
    logger.info("Préparation du récapitulatif du soir")
    
    # Récupérer les annonces du jour depuis la base de données
    today = datetime.now(timezone).strftime("%Y-%m-%d")
    announcements = get_daily_announcements(today)
    
    if announcements:
        message = "📊 <b>RÉCAPITULATIF DES ANNONCES ÉCONOMIQUES</b>\n\n"
        
        for ann in announcements:
            time_str = datetime.strptime(ann['time'], '%Y-%m-%d %H:%M:%S').strftime('%H:%M')
            message += f"• <b>{time_str}</b> - {ann['country']} - {ann['event']}\n"
            message += f"  Résultat: <b>{ann['actual']}</b> (Prévision: {ann['forecast']}, Précédent: {ann['previous']})\n"
            message += f"  Impact XAUUSD: <b>{ann['effect']}</b> - Signal: <b>{ann['signal']}</b>\n\n"
    else:
        message = "📊 <b>AUCUNE ANNONCE IMPORTANTE AUJOURD'HUI</b>\n\n"
        message += "Aucune annonce économique à impact moyen ou fort n'a été publiée aujourd'hui."
    
    await send_message(context.job.chat_id, message)

async def check_imminent_announcements():
    """Vérifie les annonces dans les 10 minutes et envoie des alertes"""
    now = datetime.now(timezone)
    ten_minutes_later = now + timedelta(minutes=10)
    
    events = fetch_economic_events()
    
    imminent_events = events[
        (events['time'] >= now) & 
        (events['time'] <= ten_minutes_later)
    ]
    
    for _, event in imminent_events.iterrows():
        event_time = event['time'].strftime('%H:%M')
        message = "⚠️ <b>ALERTE ANNONCE IMMINENTE</b>\n\n"
        message += f"<b>{event['event']}</b> ({event['country']}) dans 10 minutes à <b>{event_time}</b>\n\n"
        message += f"📊 Prévision: <b>{event['forecast']}</b>\n"
        message += f"📈 Précédent: <b>{event['previous']}</b>\n"
        message += f"🎯 Impact: <b>{event['impact']}</b>\n\n"
        message += "<i>Préparez-vous à une volatilité potentielle sur XAUUSD</i>"
        
        # Envoyer à tous les utilisateurs abonnés
        # Dans une implémentation réelle, il faudrait itérer sur tous les utilisateurs
        await send_message("USER_CHAT_ID", message)  # Remplacer par un vrai chat_id

async def monitor_announcements():
    """Surveille les annonces en temps réel"""
    now = datetime.now(timezone)
    
    events = fetch_economic_events()
    
    # Vérifier les annonces qui viennent d'être publiées (dans les 5 dernières minutes)
    recent_events = events[
        (events['time'] <= now) & 
        (events['time'] >= now - timedelta(minutes=5)) &
        (events['actual'].notnull())
    ]
    
    for _, event in recent_events.iterrows():
        # Vérifier si l'annonce a déjà été traitée
        if not get_announcement_by_time(event['time']):
            signal, effect = get_xauusd_signal(
                event['event'], 
                event['actual'], 
                event['forecast'], 
                event['previous']
            )
            
            # Sauvegarder en base de données
            save_announcement({
                'time': event['time'],
                'country': event['country'],
                'event': event['event'],
                'actual': event['actual'],
                'forecast': event['forecast'],
                'previous': event['previous'],
                'impact': event['impact'],
                'signal': signal,
                'effect': effect
            })
            
            event_time = event['time'].strftime('%H:%M')
            message = "📢 <b>ANNONCE PUBLIÉE</b>\n\n"
            message += f"<b>{event['event']}</b> ({event['country']}) à <b>{event_time}</b>\n\n"
            message += f"📊 Résultat: <b>{event['actual']}</b>\n"
            message += f"📈 Prévision: {event['forecast']} | Précédent: {event['previous']}\n"
            message += f"🎯 Impact: <b>{event['impact']}</b>\n\n"
            message += f"📉 Impact XAUUSD: <b>{effect}</b>\n"
            message += f"🎯 Signal: <b>{signal}</b>"
            
            # Envoyer à tous les utilisateurs abonnés
            await send_message("USER_CHAT_ID", message)  # Remplacer par un vrai chat_id

def get_xauusd_signal(event, actual, forecast, previous):
    """Détermine un signal basé sur l'annonce économique pour XAUUSD"""
    # Règles simplifiées (à affiner selon chaque indicateur)
    try:
        actual_val = float(actual) if actual != "N/A" else 0
        forecast_val = float(forecast) if forecast != "N/A" else 0
    except (ValueError, TypeError):
        return "Neutre", "Indéterminé"
    
    if actual_val > forecast_val:
        # Meilleures que prévu données économiques → USD fort → XAUUSD baissier
        if event in ["Nonfarm Payrolls", "CPI", "Retail Sales", "GDP", "Interest Rate Decision"]:
            return "Vente", "Baissier"
        # Pour d'autres indicateurs, l'impact peut être différent
        else:
            return "Neutre", "Indéterminé"
    elif actual_val < forecast_val:
        # Données plus faibles que prévu → USD faible → XAUUSD haussier
        if event in ["Nonfarm Payrolls", "CPI", "Retail Sales", "GDP", "Interest Rate Decision"]:
            return "Achat", "Haussier"
        else:
            return "Neutre", "Indéterminé"
    else:
        return "Neutre", "Aucun changement"

def main():
    """Fonction principale"""
    # Initialisation de la base de données
    init_db()
    
    # Planification des tâches
    scheduler = AsyncIOScheduler(timezone=timezone)
    
    # Résumé matinal à 6h
    scheduler.add_job(
        morning_summary,
        trigger=CronTrigger(hour=6, minute=0, timezone=timezone),
        args=[application]
    )
    
    # Récapitulatif du soir à 19h
    scheduler.add_job(
        evening_recap,
        trigger=CronTrigger(hour=19, minute=0, timezone=timezone),
        args=[application]
    )
    
    # Vérification des annonces imminentes toutes les minutes
    scheduler.add_job(
        check_imminent_announcements,
        trigger='interval',
        minutes=1
    )
    
    # Surveillance des annonces publiées toutes les minutes
    scheduler.add_job(
        monitor_announcements,
        trigger='interval',
        minutes=1
    )
    
    # Démarrage du scheduler
    scheduler.start()
    
    # Commandes du bot Telegram
    application.add_handler(CommandHandler("start", start))
    
    # Démarrage du bot
    application.run_polling()

if __name__ == "__main__":
    main()