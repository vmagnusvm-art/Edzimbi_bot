from telegram import Update
from telegram.ext import ContextTypes
from database import get_daily_announcements
from datetime import datetime

async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande pour obtenir les annonces du jour"""
    today = datetime.now().strftime("%Y-%m-%d")
    announcements = get_daily_announcements(today)
    
    if announcements:
        message = "📅 <b>ANNONCES DU JOUR</b>\n\n"
        
        for ann in announcements:
            time_str = datetime.strptime(ann['time'], '%Y-%m-%d %H:%M:%S').strftime('%H:%M')
            message += f"• <b>{time_str}</b> - {ann['country']} - {ann['event']} (Impact: {ann['impact']})\n"
    else:
        message = "📅 <b>AUCUNE ANNONCE IMPORTANTE AUJOURD'HUI</b>\n\n"
        message += "Aucune annonce économique à impact moyen ou fort n'est prévue aujourd'hui."
    
    await update.message.reply_text(message, parse_mode='HTML')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande d'aide"""
    help_text = """
🤖 <b>COMMANDES DISPONIBLES</b>

/start - Démarrer le bot
/today - Voir les annonces du jour
/help - Afficher ce message d'aide

<b>FONCTIONNALITÉS AUTOMATIQUES</b>
• Résumé quotidien à 6h
• Alertes 10min avant les annonces importantes
• Notifications après publication des résultats
• Récapitulatif à 19h
"""
    await update.message.reply_text(help_text, parse_mode='HTML')