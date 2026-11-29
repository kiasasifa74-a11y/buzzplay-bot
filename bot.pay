from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler
import sqlite3
import os

TOKEN = os.environ.get("BOT_TOKEN")
BONUS = 700

conn = sqlite3.connect('referral.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users 
             (user_id INTEGER PRIMARY KEY, username TEXT, 
              referred_by INTEGER, referral_count INTEGER DEFAULT 0,
              saldo INTEGER DEFAULT 0, tugas_selesai INTEGER DEFAULT 0)''')
conn.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    username = user.username or str(user_id)
    
    referred_by = None
    if context.args and context.args[0].startswith('ref_'):
        try:
            referred_by = int(context.args[0].replace('ref_', ''))
        except:
            pass
    
    c.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", 
              (user_id, username))
    
    if referred_by and referred_by != user_id:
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
         InlineKeyboardButton("💎 SALDO SAYA", callback_data="saldo")],
        [InlineKeyboardButton("👥 REFFERAL", callback_data="referral"),
         InlineKeyboardButton("🎁 EVENT", callback_data="event")],
        [InlineKeyboardButton("📊 RIWAYAT", callback_data="riwayat"),
         InlineKeyboardButton("🏆 LEADERBOARD", callback_data="leaderboard")],
        [InlineKeyboardButton("📁 AKUN SAYA", callback_data="akun")],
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

async def menu_utama(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username = query.from_user.username or str(user_id)
    
    c.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", 
              (user_id, username))
    
    referral_link = f"https://t.me/Buzzplay_bot?start=ref_{user_id}"
    c.execute("SELECT referral_count FROM users WHERE user_id = ?", (user_id,))
    ref_count = c.fetchone()[0]
    total_bonus = ref_count * BONUS
    
    keyboard = [
        [InlineKeyboardButton("⚡ AMBIL TUGAS", callback_data="tugas")],
        [InlineKeyboardButton("🧧 REDEEM", callback_data="redeem"),
         InlineKeyboardButton("💎 SALDO SAYA", callback_data="saldo")],
        [InlineKeyboardButton("👥 REFFERAL", callback_data="referral"),
         InlineKeyboardButton("🎁 EVENT", callback_data="event")],
        [InlineKeyboardButton("📊 RIWAYAT", callback_data="riwayat"),
         InlineKeyboardButton("🏆 LEADERBOARD", callback_data="leaderboard")],
        [InlineKeyboardButton("📁 AKUN SAYA", callback_data="akun")],
    ]
    
    text = f"""🎮 BUZZPLAY ID - Menu Utama
👤 Halo @{username}!

👥 Referral: {ref_count} orang
💵 Total bonus: Rp{total_bonus}

Pilih menu di bawah 👇"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_tugas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("📘 TUGAS FACEBOOK", callback_data="tugas_fb")],
        [InlineKeyboardButton("🎵 TUGAS TIKTOK", callback_data="tugas_tt")],
        [InlineKeyboardButton("📷 TUGAS INSTAGRAM", callback_data="tugas_ig")],
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = """📋 PILIH TUGAS
━━━━━━━━━━━━━━━━━━━━━━

💰 Facebook: Rp500/tugas
💰 TikTok: Rp700/tugas
💰 Instagram: Rp600/tugas

Pilih tugas di bawah 👇"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = """✨🎫 REDEEM VOUCHER 🎫✨
━━━━━━━━━━━━━━━━━━━━━━

🎫 Voucher aktif Anda: belum ada

⌨️ Kirim kode voucher Anda sekarang."""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    c.execute("SELECT saldo FROM users WHERE user_id = ?", (user_id,))
    saldo = c.fetchone()[0]
    
    keyboard = [
        [InlineKeyboardButton("DANA", callback_data="wd_dana"),
         InlineKeyboardButton("GoPay", callback_data="wd_gopay")],
        [InlineKeyboardButton("OVO", callback_data="wd_ovo"),
         InlineKeyboardButton("ShopeePay", callback_data="wd_shopee")],
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = f"""✨🎀 DOMPET SAYA 🎀✨
━━━━━━━━━━━━━━━━━━━━━━

💳 Saldo: Rp{saldo}
🏧 Minimal withdraw: Rp10.000
🏧 Maksimal: Rp20.000/hari

👇 Pilih metode penarikan:"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
         url=f"https://t.me/share/url?url={referral_link}&text=Join%20BUZZPLAY%20ID!")],
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = f"""👥 REFFERAL PROGRAM 👥
━━━━━━━━━━━━━━━━━━━━━━

👤 Teman bergabung: {ref_count} orang
💰 Bonus per teman: Rp{BONUS}
💵 Total bonus: Rp{total_bonus}

🔗 Link Referral Anda:
{referral_link}"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    c.execute("SELECT username, referral_count FROM users ORDER BY referral_count DESC LIMIT 6")
    top_users = c.fetchall()
    
    medal = ["🥇", "🥈", "🥉", "🏅", "🏅", "🏅"]
    leaderboard_text = ""
    for i, (username, count) in enumerate(top_users):
        leaderboard_text += f"{medal[i]} @{username or 'Anonim'} - {count} referral\n"
    
    if not top_users:
        leaderboard_text = "Belum ada peserta\n"
    
    keyboard = [
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = f"""🏆 LEADERBOARD HARI INI 🏆
━━━━━━━━━━━━━━━━━━━━━━

🎁 Hadiah Harian:
🥇 #1 Rp15.000
🥈 #2 Rp10.000
🥉 #3 Rp5.000

📊 Top Referral:
{leaderboard_text}"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_event(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = """🎁 EVENT SPESIAL 🎁
━━━━━━━━━━━━━━━━━━━━━━

🔥 Belum ada event aktif"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = """📊 RIWAYAT TRANSAKSI 📊
━━━━━━━━━━━━━━━━━━━━━━

Belum ada transaksi."""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def menu_akun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username = query.from_user.username or str(user_id)
    
    c.execute("SELECT saldo, tugas_selesai, referral_count FROM users WHERE user_id = ?", (user_id,))
    saldo, tugas, ref = c.fetchone()
    
    keyboard = [
        [InlineKeyboardButton("◀️ BALIK MENU", callback_data="menu_utama")],
    ]
    
    text = f"""📁 AKUN SAYA 📁
━━━━━━━━━━━━━━━━━━━━━━

👤 Username: @{username}
🆔 ID: {user_id}

💰 Saldo: Rp{saldo}
✅ Tugas selesai: {tugas}
👥 Referral: {ref} orang"""
    
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def tugas_fb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton("◀️ KEMBALI", callback_data="tugas")]]
    await query.edit_message_text("📘 TUGAS FACEBOOK\n\n1. Follow page kami\n2. Like 3 postingan\n3. Share 1 postingan\n\n💰 Reward: Rp500", reply_markup=InlineKeyboardMarkup(keyboard))

async def tugas_tt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton("◀️ KEMBALI", callback_data="tugas")]]
    await query.edit_message_text("🎵 TUGAS TIKTOK\n\n1. Follow akun kami\n2. Like 5 video\n3. Comment 1 video\n\n💰 Reward: Rp700", reply_markup=InlineKeyboardMarkup(keyboard))

async def tugas_ig(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keyboard = [[InlineKeyboardButton("◀️ KEMBALI", callback_data="tugas")]]
    await query.edit_message_text("📷 TUGAS INSTAGRAM\n\n1. Follow akun kami\n2. Like 5 postingan\n3. Story mention\n\n💰 Reward: Rp600", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    handlers = {
        "menu_utama": menu_utama,
        "tugas": menu_tugas,
        "redeem": menu_redeem,
        "saldo": menu_saldo,
        "referral": menu_referral,
        "leaderboard": menu_leaderboard,
        "event": menu_event,
        "riwayat": menu_riwayat,
        "akun": menu_akun,
        "tugas_fb": tugas_fb,
        "tugas_tt": tugas_tt,
        "tugas_ig": tugas_ig,
    }
    
    if data in handlers:
        await handlers[data](update, context)
    else:
        await query.answer("Segera hadir!")

# JALANKAN BOT
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button_handler))

print("✅ Bot Buzzplay ID berjalan di Railway!")
app.run_polling()
