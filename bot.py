import os, sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters

TOKEN = os.environ.get("BOT_TOKEN")
OWNER_ID = int(os.environ.get("OWNER_ID", "8251688111"))
BONUS = 700
MIN_WD = 10000

conn = sqlite3.connect('buzzplay.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, referred_by INTEGER, referral_count INTEGER DEFAULT 0, saldo INTEGER DEFAULT 0, tugas_selesai INTEGER DEFAULT 0)''')
c.execute('''CREATE TABLE IF NOT EXISTS misi (id INTEGER PRIMARY KEY AUTOINCREMENT, platform TEXT, target TEXT, kuota INTEGER, sisa INTEGER, reward INTEGER, aktif INTEGER DEFAULT 1)''')
c.execute('''CREATE TABLE IF NOT EXISTS submission (id INTEGER PRIMARY KEY AUTOINCREMENT, misi_id INTEGER, user_id INTEGER, bukti TEXT, status TEXT DEFAULT 'pending')''')
c.execute('''CREATE TABLE IF NOT EXISTS penarikan (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, nominal INTEGER, metode TEXT, nomor TEXT, status TEXT DEFAULT 'pending')''')
c.execute('''CREATE TABLE IF NOT EXISTS voucher (kode TEXT PRIMARY KEY, nominal INTEGER, digunakan INTEGER DEFAULT 0)''')
conn.commit()

def is_owner(uid): return uid == OWNER_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    uname = update.effective_user.username or str(uid)
    referred_by = None
    if context.args and context.args[0].startswith('ref_'):
        try: referred_by = int(context.args[0].replace('ref_', ''))
        except: pass
    c.execute("INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)", (uid, uname))
    if referred_by and referred_by != uid:
        c.execute("UPDATE users SET referred_by=? WHERE user_id=?", (referred_by, uid))
        c.execute("UPDATE users SET referral_count=referral_count+1 WHERE user_id=?", (referred_by,))
    conn.commit()
    link = f"https://t.me/Buzzplay_bot?start=ref_{uid}"
    c.execute("SELECT saldo, tugas_selesai, referral_count FROM users WHERE user_id=?", (uid,))
    saldo, tugas, ref = c.fetchone()
    
    # MENU UTAMA - POSISI RAPI
    kb = [
        [InlineKeyboardButton("⚡ AMBIL TUGAS", callback_data="list_misi")],
        [InlineKeyboardButton("🧧 REDEEM", callback_data="redeem"), InlineKeyboardButton("💎 SALDO SAYA", callback_data="saldo")],
        [InlineKeyboardButton("👥 REFFERAL", callback_data="referral")],
        [InlineKeyboardButton("🎁 EVENT", callback_data="event")],
        [InlineKeyboardButton("📊 RIWAYAT", callback_data="riwayat"), InlineKeyboardButton("🏆 LEADERBOARD", callback_data="leaderboard")],
        [InlineKeyboardButton("📁 AKUN SAYA", callback_data="akun")],
    ]
    if is_owner(uid): kb.append([InlineKeyboardButton("👑 ADMIN PANEL", callback_data="admin_panel")])
    
    text = f"🎮 Selamat datang di BUZZPLAY ID!\n👤 Halo @{uname}!\n\n🔗 Link Referral:\n{link}\n\n👥 Teman bergabung: {ref} orang\n💰 Bonus per teman: Rp{BONUS}\n💵 Total bonus: Rp{ref*BONUS}\n\n✨ Bagikan link ini ke teman-temanmu!"
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(kb))

async def list_misi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT id, platform, target, sisa, reward FROM misi WHERE aktif=1 AND sisa>0")
    rows = c.fetchall()
    text = "📋 MISI TERSEDIA:\n\n" if rows else "📭 Belum ada misi."
    for r in rows: text += f"#{r[0]} {r[1].upper()} | {r[2]}\n💰 Rp{r[4]} | Sisa: {r[3]}\n\n"
    kb = [[InlineKeyboardButton(f"#{r[0]} {r[1].upper()} - Rp{r[4]}", callback_data=f"kerjakan_{r[0]}")] for r in rows]
    kb.append([InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")])
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup(kb))

async def kerjakan_misi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    mid = int(q.data.split("_")[1])
    c.execute("SELECT platform, target, reward FROM misi WHERE id=? AND aktif=1 AND sisa>0", (mid,))
    row = c.fetchone()
    if not row: return await q.edit_message_text("❌ Misi habis.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="list_misi")]]))
    context.user_data['pending_misi'] = mid
    await q.edit_message_text(f"🎯 MISI #{mid}\n📱 {row[0].upper()}\n👤 {row[1]}\n💰 Rp{row[2]}\n\n👉 Follow target, lalu KIRIM SCREENSHOT ke chat ini!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BATAL", callback_data="list_misi")]]))

async def menu_redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    context.user_data['pending_redeem'] = True
    await q.edit_message_text("🧧 REDEEM VOUCHER\n\n⌨️ Kirim kode voucher kamu sekarang.\n\nContoh: BUZZ2026", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]))

async def menu_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT saldo FROM users WHERE user_id=?", (q.from_user.id,))
    saldo = c.fetchone()[0]
    kb = [
        [InlineKeyboardButton("DANA", callback_data="wd_dana"), InlineKeyboardButton("GoPay", callback_data="wd_gopay")],
        [InlineKeyboardButton("OVO", callback_data="wd_ovo"), InlineKeyboardButton("ShopeePay", callback_data="wd_shopee")],
        [InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")],
    ]
    await q.edit_message_text(f"💎 SALDO SAYA\n━━━━━━━━━━━━━━\n💰 Saldo: Rp{saldo}\n🏧 Minimal WD: Rp{MIN_WD}\n\nPilih metode penarikan:", reply_markup=InlineKeyboardMarkup(kb))

async def pilih_wd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    metode = q.data.split("_")[1].upper()
    c.execute("SELECT saldo FROM users WHERE user_id=?", (q.from_user.id,))
    saldo = c.fetchone()[0]
    if saldo < MIN_WD: return await q.edit_message_text(f"❌ Saldo Rp{saldo} < Rp{MIN_WD}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="saldo")]]))
    context.user_data['pending_wd'] = metode
    await q.edit_message_text(f"💸 PENARIKAN {metode}\nSaldo: Rp{saldo}\n\nKirim nomor {metode} kamu:", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BATAL", callback_data="saldo")]]))

async def menu_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id
    link = f"https://t.me/Buzzplay_bot?start=ref_{uid}"
    c.execute("SELECT referral_count FROM users WHERE user_id=?", (uid,))
    ref = c.fetchone()[0]
    kb = [[InlineKeyboardButton("📤 Bagikan", url=f"https://t.me/share/url?url={link}&text=Join%20BUZZPLAY!")], [InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]
    await q.edit_message_text(f"👥 REFFERAL\n━━━━━━━━━━━━━━\n👤 Teman bergabung: {ref} orang\n💰 Bonus per teman: Rp{BONUS}\n💵 Total bonus: Rp{ref*BONUS}\n\n🔗 Link Referral:\n{link}", reply_markup=InlineKeyboardMarkup(kb))

async def menu_event(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    await q.edit_message_text("🎁 EVENT SPESIAL\n━━━━━━━━━━━━━━\n\n🔥 Belum ada event aktif.\n\nStay tuned!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]))

async def menu_riwayat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id
    c.execute("SELECT s.id, s.misi_id, s.status, m.reward FROM submission s JOIN misi m ON s.misi_id=m.id WHERE s.user_id=? ORDER BY s.id DESC LIMIT 10", (uid,))
    rows = c.fetchall()
    text = "📊 RIWAYAT TRANSAKSI\n━━━━━━━━━━━━━━\n\n" + ("\n".join([f"#{r[0]} | Misi {r[1]} | {r[2]} | Rp{r[3]}" for r in rows]) if rows else "Belum ada transaksi.")
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]))

async def menu_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT username, referral_count FROM users ORDER BY referral_count DESC LIMIT 6")
    rows = c.fetchall()
    medal = ["🥇","🥈","🥉","🏅","🏅","🏅"]
    text = "🏆 LEADERBOARD HARI INI\n━━━━━━━━━━━━━━\n\n🎁 Hadiah:\n🥇 #1 Rp15.000\n🥈 #2 Rp10.000\n🥉 #3 Rp5.000\n\n📊 Top Referral:\n" + ("\n".join([f"{medal[i]} @{r[0] or 'Anon'} - {r[1]} ref" for i, r in enumerate(rows)]) if rows else "Belum ada peserta.")
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]))

async def menu_akun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id
    c.execute("SELECT saldo, tugas_selesai, referral_count FROM users WHERE user_id=?", (uid,))
    s, t, r = c.fetchone()
    await q.edit_message_text(f"📁 AKUN SAYA\n━━━━━━━━━━━━━━\n👤 @{q.from_user.username or uid}\n🆔 {uid}\n\n💰 Saldo: Rp{s}\n✅ Tugas selesai: {t}\n👥 Referral: {r} orang", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")]]))

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    if not is_owner(q.from_user.id): return await q.edit_message_text("❌ Khusus owner!")
    c.execute("SELECT COUNT(*) FROM submission WHERE status='pending'"); sp = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM penarikan WHERE status='pending'"); wp = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM misi WHERE aktif=1"); ma = c.fetchone()[0]
    kb = [
        [InlineKeyboardButton(f"📥 Sub Pending ({sp})", callback_data="list_sub")],
        [InlineKeyboardButton(f"💸 WD Pending ({wp})", callback_data="list_wd")],
        [InlineKeyboardButton(f"📋 Misi Aktif ({ma})", callback_data="list_misi_admin")],
        [InlineKeyboardButton("➕ Tambah Misi", callback_data="info_add")],
        [InlineKeyboardButton("🎫 Tambah Voucher", callback_data="info_voucher")],
        [InlineKeyboardButton("◀️ KEMBALI", callback_data="kembali")],
    ]
    await q.edit_message_text("👑 ADMIN PANEL", reply_markup=InlineKeyboardMarkup(kb))

async def list_sub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT s.id, s.misi_id, s.user_id, m.reward FROM submission s JOIN misi m ON s.misi_id=m.id WHERE s.status='pending' ORDER BY s.id DESC LIMIT 20")
    rows = c.fetchall()
    text = "📥 SUBMISSION PENDING\n\n" + ("\n".join([f"#{r[0]} | Misi {r[1]} | User {r[2]} | Rp{r[3]}" for r in rows]) if rows else "Kosong.") + "\n\nACC: /acc <id>\nREJ: /rej <id>"
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="admin_panel")]]))

async def list_wd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT id, user_id, nominal, metode, nomor FROM penarikan WHERE status='pending' ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    text = "💸 WD PENDING\n\n" + ("\n".join([f"#{r[0]} | User {r[1]} | Rp{r[2]} | {r[3]} | {r[4]}" for r in rows]) if rows else "Kosong.") + "\n\nACC: /wdacc <id>\nREJ: /wdrej <id>"
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="admin_panel")]]))

async def list_misi_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    c.execute("SELECT id, platform, target, sisa, kuota, reward FROM misi WHERE aktif=1")
    rows = c.fetchall()
    text = "📋 MISI AKTIF\n\n" + ("\n".join([f"#{r[0]} {r[1]} | {r[2]} | {r[3]}/{r[4]} | Rp{r[5]}" for r in rows]) if rows else "Kosong.") + "\n\nHapus: /hapusmisi <id>"
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="admin_panel")]]))

async def info_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    await q.edit_message_text("➕ TAMBAH MISI\n\nKetik di chat:\n/addmisi instagram @target 1000 25\n\nFormat: /addmisi <platform> <target> <kuota> <reward>", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="admin_panel")]]))

async def info_voucher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    await q.edit_message_text("🎫 TAMBAH VOUCHER\n\nKetik di chat:\n/addvoucher BUZZ2026 5000\n\nFormat: /addvoucher <kode> <nominal>", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ BALIK", callback_data="admin_panel")]]))

async def kembali(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    uid = q.from_user.id
    kb = [
        [InlineKeyboardButton("⚡ AMBIL TUGAS", callback_data="list_misi")],
        [InlineKeyboardButton("🧧 REDEEM", callback_data="redeem"), InlineKeyboardButton("💎 SALDO SAYA", callback_data="saldo")],
        [InlineKeyboardButton("👥 REFFERAL", callback_data="referral")],
        [InlineKeyboardButton("🎁 EVENT", callback_data="event")],
        [InlineKeyboardButton("📊 RIWAYAT", callback_data="riwayat"), InlineKeyboardButton("🏆 LEADERBOARD", callback_data="leaderboard")],
        [InlineKeyboardButton("📁 AKUN SAYA", callback_data="akun")],
    ]
    if is_owner(uid): kb.append([InlineKeyboardButton("👑 ADMIN PANEL", callback_data="admin_panel")])
    await q.edit_message_text("🎮 BUZZPLAY ID - Menu Utama\nPilih menu 👇", reply_markup=InlineKeyboardMarkup(kb))

async def add_misi_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return await update.reply_text("❌ Khusus owner!")
    if len(context.args) < 4: return await update.reply_text("Format: /addmisi <platform> <target> <kuota> <reward>\nContoh: /addmisi instagram @buzzplay 1000 25")
    plat, target, kuota, reward = context.args[0], context.args[1], int(context.args[2]), int(context.args[3])
    c.execute("INSERT INTO misi (platform, target, kuota, sisa, reward) VALUES (?,?,?,?,?)", (plat, target, kuota, kuota, reward))
    conn.commit()
    await update.reply_text(f"✅ Misi #{c.lastrowid} dibuat!\n{plat.upper()} | {target} | Kuota {kuota} | Rp{reward}")

async def hapus_misi_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return
    if not context.args: return await update.reply_text("Format: /hapusmisi <id>")
    c.execute("UPDATE misi SET aktif=0 WHERE id=?", (int(context.args[0]),))
    conn.commit()
    await update.reply_text(f"✅ Misi #{context.args[0]} dinonaktifkan.")

async def add_voucher_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return await update.reply_text("❌ Khusus owner!")
    if len(context.args) < 2: return await update.reply_text("Format: /addvoucher <kode> <nominal>\nContoh: /addvoucher BUZZ2026 5000")
    kode, nominal = context.args[0].upper(), int(context.args[1])
    c.execute("INSERT INTO voucher (kode, nominal) VALUES (?, ?)", (kode, nominal))
    conn.commit()
    await update.reply_text(f"✅ Voucher {kode} dibuat! Nominal: Rp{nominal}")

async def acc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return
    if not context.args: return await update.reply_text("Format: /acc <id_sub>")
    sid = int(context.args[0])
    c.execute("SELECT misi_id, user_id FROM submission WHERE id=? AND status='pending'", (sid,))
    row = c.fetchone()
    if not row: return await update.reply_text("❌ Tidak ada.")
    mid, uid = row
    c.execute("SELECT reward FROM misi WHERE id=?", (mid,))
    reward = c.fetchone()[0]
    c.execute("UPDATE submission SET status='approved' WHERE id=?", (sid,))
    c.execute("UPDATE users SET saldo=saldo+?, tugas_selesai=tugas_selesai+1 WHERE user_id=?", (reward, uid))
    c.execute("UPDATE misi SET sisa=sisa-1 WHERE id=?", (mid,))
    conn.commit()
    await update.reply_text(f"✅ ACC #{sid}! Rp{reward} → User {uid}")
    try: await context.bot.send_message(uid, f"🎉 Misi #{mid} di-ACC! +Rp{reward}")
    except: pass

async def rej_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return
    if not context.args: return await update.reply_text("Format: /rej <id_sub>")
    sid = int(context.args[0])
    c.execute("SELECT user_id FROM submission WHERE id=? AND status='pending'", (sid,))
    row = c.fetchone()
    if not row: return await update.reply_text("❌ Tidak ada.")
    c.execute("UPDATE submission SET status='rejected' WHERE id=?", (sid,))
    conn.commit()
    await update.reply_text(f"❌ REJ #{sid}.")

async def wdacc_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return
    if not context.args: return await update.reply_text("Format: /wdacc <id>")
    wid = int(context.args[0])
    c.execute("SELECT user_id, nominal FROM penarikan WHERE id=? AND status='pending'", (wid,))
    row = c.fetchone()
    if not row: return await update.reply_text("❌ Tidak ada.")
    uid, nom = row
    c.execute("UPDATE penarikan SET status='selesai' WHERE id=?", (wid,))
    conn.commit()
    await update.reply_text(f"✅ WD #{wid} selesai. Rp{nom} → User {uid}")
    try: await context.bot.send_message(uid, f"🎉 WD Rp{nom} sudah ditransfer!")
    except: pass

async def wdrej_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id): return
    if not context.args: return await update.reply_text("Format: /wdrej <id>")
    wid = int(context.args[0])
    c.execute("SELECT user_id, nominal FROM penarikan WHERE id=? AND status='pending'", (wid,))
    row = c.fetchone()
    if not row: return await update.reply_text("❌ Tidak ada.")
    uid, nom = row
    c.execute("UPDATE penarikan SET status='ditolak' WHERE id=?", (wid,))
    c.execute("UPDATE users SET saldo=saldo+? WHERE user_id=?", (nom, uid))
    conn.commit()
    await update.reply_text(f"❌ WD #{wid} ditolak. Saldo Rp{nom} dikembalikan.")

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    # Handle foto (bukti misi)
    if update.message.photo and 'pending_misi' in context.user_data:
        mid = context.user_data.pop('pending_misi')
        c.execute("INSERT INTO submission (misi_id, user_id, bukti) VALUES (?,?,?)", (mid, uid, "foto"))
        conn.commit()
        await update.reply_text(f"✅ Bukti terkirim! Sub #{c.lastrowid}. Tunggu ACC admin.")
        return
    # Handle text nomor WD
    if update.message.text and 'pending_wd' in context.user_data:
        metode = context.user_data.pop('pending_wd')
        nomor = update.message.text.strip()
        c.execute("SELECT saldo FROM users WHERE user_id=?", (uid,))
        saldo = c.fetchone()[0]
        if saldo < MIN_WD: return await update.reply_text(f"❌ Saldo Rp{saldo} < Rp{MIN_WD}")
        c.execute("INSERT INTO penarikan (user_id, nominal, metode, nomor) VALUES (?,?,?,?)", (uid, saldo, metode, nomor))
        c.execute("UPDATE users SET saldo=0 WHERE user_id=?", (uid,))
        conn.commit()
        await update.reply_text(f"✅ WD #{c.lastrowid} diajukan! Rp{saldo} → {metode} {nomor}")
        return
    # Handle text kode voucher
    if update.message.text and context.user_data.get('pending_redeem'):
        context.user_data.pop('pending_redeem')
        kode = update.message.text.strip().upper()
        c.execute("SELECT nominal FROM voucher WHERE kode=? AND digunakan=0", (kode,))
        row = c.fetchone()
        if not row: return await update.reply_text("❌ Voucher tidak valid atau sudah digunakan.")
        nominal = row[0]
        c.execute("UPDATE voucher SET digunakan=1 WHERE kode=?", (kode,))
        c.execute("UPDATE users SET saldo=saldo+? WHERE user_id=?", (nominal, uid))
        conn.commit()
        await update.reply_text(f"🎉 Voucher {kode} berhasil!\n💰 +Rp{nominal} masuk saldo!")
        return

async def btn_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    data = q.data
    handlers = {
        "list_misi": list_misi, "saldo": menu_saldo, "referral": menu_referral,
        "event": menu_event, "riwayat": menu_riwayat, "leaderboard": menu_leaderboard,
        "akun": menu_akun, "kembali": kembali, "admin_panel": admin_panel,
        "redeem": menu_redeem,
        "list_sub": list_sub, "list_wd": list_wd, "list_misi_admin": list_misi_admin,
        "info_add": info_add, "info_voucher": info_voucher,
    }
    if data.startswith("kerjakan_"): await kerjakan_misi(update, context)
    elif data.startswith("wd_"): await pilih_wd(update, context)
    elif data in handlers: await handlers[data](update, context)
    else: await q.answer("Segera hadir!")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addmisi", add_misi_cmd))
app.add_handler(CommandHandler("hapusmisi", hapus_misi_cmd))
app.add_handler(CommandHandler("addvoucher", add_voucher_cmd))
app.add_handler(CommandHandler("acc", acc_cmd))
app.add_handler(CommandHandler("rej", rej_cmd))
app.add_handler(CommandHandler("wdacc", wdacc_cmd))
app.add_handler(CommandHandler("wdrej", wdrej_cmd))
app.add_handler(CallbackQueryHandler(btn_handler))
app.add_handler(MessageHandler(filters.PHOTO | (filters.TEXT & ~filters.COMMAND), handle_msg))

print("✅ Bot Buzzplay ID berjalan!")
app.run_polling()
