from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes
import sqlite3
import os

TOKEN = os.environ.get("BOT_TOKEN")
BONUS = 700

conn = sqlite3.connect('referral.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users 
             (user_id INTEGER PRIMARY KEY, username TEXT, 
              referred_by INTEGER, referral_count INTEGER DEFAULT 0)''')
conn.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    username = user.username or str(user_id)
    
    referred_by = None
    if context.args and context.args[0].startswith('ref_'):
        referred_by = int(context.args[0].replace('ref_', ''))
    
    c.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", 
              (user_id, username))
    
    if referred_by:
        c.execute("UPDATE users SET referred_by = ? WHERE user_id = ?", 
                  (referred_by, user_id))
        c.execute("UPDATE users SET referral_count = referral_count + 1 WHERE user_id = ?", 
                  (referred_by,))
        conn.commit()
    
    referral_link = f"https://t.me/Buzzplay_bot?start=ref_{user_id}"
    
    c.execute("SELECT referral_count FROM users WHERE user_id = ?", (user_id,))
    ref_count = c.fetchone()[0]
    total_bonus = ref_count * BONUS
    
    keyboard = [
        [InlineKeyboardButton("⚡ AMBIL TUGAS", callback_data="tugas")],
        [InlineKeyboardButton("🧧 REDEEM", callback_data="redeem"),
         InlineKeyboardButton("💎 SALDO", callback_data="saldo")],
        [InlineKeyboardButton("👥 REFFERAL", callback_data="referral")],
        [InlineKeyboardButton("🏆 LEADERBOARD", callback_data="leaderboard")],
    ]
    
    text = f"""🎮 Selamat datang di BUZZPLAY ID!
👤 Halo @{username}!

🔗 Link Referral Anda:
{referral_link}

👥 Teman bergabung: {ref_count} orang
💰 Bonus per teman: Rp{BONUS}
💵 Total bonus: Rp{total_bonus}

✨ Bagikan link ini ke teman-temanmu!"""
    
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def referral_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username = query.from_user.username or str(user_id)
    referral_link = f"https://t.me/Buzzplay_bot?start=ref_{user_id}"
    
    c.execute("SELECT referral_count FROM users WHERE user_id = ?", (user_id,))
    ref_count = c.fetchone()[0]
    total_bonus = ref_count * BONUS
    
    keyboard = [
        [InlineKeyboardButton("📤 Bagikan Link", 
         url=f"https://t.me/share/url?url={referral_link}&text=Join%20BUZZPLAY%20ID!")]
    ]
    
    text = f"""👥 REFFERAL PROGRAM 👥
━━━━━━━━━━━━━━━━━━━━━━

👤 Teman bergabung: {ref_count} orang
💰 Bonus per teman: Rp{BONUS}
💵 Total bonus: Rp{total_bonus}

🔗 Link Referral Anda:
{referral_link}

✨ Bagikan link ini ke teman-temanmu!"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "referral":
        await referral_menu(update, context)
    elif query.data == "tugas":
        await query.edit_message_text("📋 Menu Tugas - coming soon!")
    elif query.data == "redeem":
        await query.edit_message_text("🧧 Menu Redeem - coming soon!")
    elif query.data == "saldo":
        await query.edit_message_text("💎 Menu Saldo - coming soon!")
    elif query.data == "leaderboard":
        await query.edit_message_text("🏆 Menu Leaderboard - coming soon!")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("referral", referral_menu))
app.add_handler(button_handler)

print("✅ Bot Buzzplay ID berjalan di Railway!")
app.run_polling()
