from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo
)
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters
)
import sqlite3
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ================= CONFIG =================
BOT_TOKEN = "8718846319:AAFHALgwee4H3ABu_CCKy0db4oQXMcym7Co"
WEB_APP_URL = "https://dulcet-chimera-f345d5.netlify.app"
ADMIN_PANEL_URL = "https://superb-babka-7b7641.netlify.app"
ADMIN_IDS = [5422334135, 6905999879]

# ================= DATABASE =================
class Database:
    def __init__(self):
        self.db = sqlite3.connect("users.db", check_same_thread=False)
        self.cursor = self.db.cursor()
        self.init_db()
    
    def init_db(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
                user_id INTEGER PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.db.commit()
    
    def save_user(self, user_id):
        try:
            self.cursor.execute(
                "INSERT OR IGNORE INTO users(user_id) VALUES(?)",
                (user_id,)
            )
            self.db.commit()
            logger.info(f"✅ User saved: {user_id}")
        except Exception as e:
            logger.error(f"❌ Database error saving user: {e}")
    
    def get_users(self):
        try:
            self.cursor.execute("SELECT user_id FROM users")
            users = [row[0] for row in self.cursor.fetchall()]
            logger.info(f"📊 Total users: {len(users)}")
            return users
        except Exception as e:
            logger.error(f"❌ Database error getting users: {e}")
            return []
    
    def delete_user(self, user_id):
        try:
            self.cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            self.db.commit()
            logger.info(f"🗑️ User deleted: {user_id}")
        except Exception as e:
            logger.error(f"❌ Database error: {e}")

# Initialize database
db = Database()

# ================= STATES =================
PHOTO, TEXT = range(2)

# ================= CHECK ADMIN =================
def is_admin(user_id):
    return user_id in ADMIN_IDS

# ================= AD STYLE =================
def build_ad(text):
    return f"""
🔥 <b>MAXSUS REKLAMA</b>

{text}

━━━━━━━━━━━━━━
⚡ Eng yaxshi taklif
🛒 Onlayn xizmat
"""

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Save user to database
    db.save_user(user_id)
    
    keyboard = [
        [
            InlineKeyboardButton(
                "🛒 OnBozorni ochish",
                web_app=WebAppInfo(url=WEB_APP_URL)
            )
        ]
    ]
    
    await update.message.reply_text(
        f"👋 Xush kelibsiz, {user_name}! OnBozorga tashrif buyuring.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    logger.info(f"🆕 New user: {user_id} ({user_name})")

# ================= ADMIN PANEL =================
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Siz admin emassiz!")
        return
    
    keyboard = [
        [
            InlineKeyboardButton(
                "⚙️ Admin Panel",
                web_app=WebAppInfo(url=ADMIN_PANEL_URL)
            )
        ]
    ]
    
    users_count = len(db.get_users())
    await update.message.reply_text(
        f"👑 Admin panel\n📊 Jami foydalanuvchi: {users_count}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ================= STATS =================
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Siz admin emassiz!")
        return
    
    users = db.get_users()
    await update.message.reply_text(
        f"""
📊 BOT STATISTIKASI
━━━━━━━━━━━━━━
👥 Jami foydalanuvchi: {len(users)}
✅ Bot faol
🔔 Reklama yuborish: /reklama
"""
    )

# ================= REKLAMA START =================
async def reklama(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Sizda ruxsat yo'q")
        return ConversationHandler.END
    
    await update.message.reply_text(
        "📷 Reklama rasmini yuboring:\n(Rasm albatta kerak!)"
    )
    return PHOTO

# ================= PHOTO =================
async def reklama_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Ruxsat yo'q")
        return ConversationHandler.END
    
    try:
        photo_file_id = update.message.photo[-1].file_id
        context.user_data["photo"] = photo_file_id
        
        await update.message.reply_text(
            "✍️ Endi reklama matnini yuboring:"
        )
        logger.info(f"📸 Photo received from admin: {user_id}")
        return TEXT
    except Exception as e:
        logger.error(f"❌ Photo error: {e}")
        await update.message.reply_text("❌ Xato! Rasm to'g'ri yuborilmadi.")
        return ConversationHandler.END

# ================= TEXT + SEND =================
async def reklama_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Ruxsat yo'q")
        return ConversationHandler.END
    
    try:
        photo = context.user_data.get("photo")
        text = update.message.text
        users = db.get_users()
        
        if not photo:
            await update.message.reply_text("❌ Rasm topilmadi!")
            return ConversationHandler.END
        
        caption = build_ad(text)
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "🛒 O'tish",
                    web_app=WebAppInfo(url=WEB_APP_URL)
                )
            ]
        ])
        
        # 🔥 ADMIN PREVIEW
        await update.message.reply_photo(
            photo=photo,
            caption="📤 PREVIEW (Shu shunday ko'rsatiladi):\n" + caption,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        # 📊 STATUS UPDATES
        status_msg = await update.message.reply_text(
            "⏳ Reklama yuborilmoqda...\n\n"
        )
        
        sent = 0
        failed = 0
        failed_users = []
        
        # 🔥 USERLARGA YUBORISH
        for idx, target_user_id in enumerate(users):
            try:
                await context.bot.send_photo(
                    chat_id=target_user_id,
                    photo=photo,
                    caption=caption,
                    parse_mode="HTML",
                    reply_markup=keyboard,
                    read_timeout=30,
                    write_timeout=30
                )
                sent += 1
                
                # Update status every 10 sends
                if (idx + 1) % 10 == 0:
                    await status_msg.edit_text(
                        f"⏳ Yuborilmoqda... ({idx + 1}/{len(users)})\n"
                        f"✅ Yuborildi: {sent}\n"
                        f"❌ Xato: {failed}"
                    )
                
            except Exception as e:
                failed += 1
                failed_users.append(target_user_id)
                logger.warning(f"❌ Failed to send to {target_user_id}: {str(e)[:50]}")
                
                # If user was removed, delete from database
                if "bot was blocked" in str(e).lower() or "user is deactivated" in str(e).lower():
                    db.delete_user(target_user_id)
        
        # Final report
        success_rate = (sent / len(users) * 100) if users else 0
        
        report = f"""
✅ REKLAMA YUBORILDI

📊 NATIJALAR
━━━━━━━━━━━━━━
👥 Jami foydalanuvchi: {len(users)}
📤 Muvaffaqiyatli: {sent} ✅
❌ Xatolar: {failed}
📈 Muvaffaqiyat: {success_rate:.1f}%

⏱️ Reklama yakunlandi!
"""
        
        if failed > 0:
            report += f"\n⚠️ {failed} ta foydalanuvchi bloklagan yoki o'chirib tashlaganlar."
        
        await update.message.reply_text(report)
        logger.info(f"📤 Reklama yakunlandi: {sent} sent, {failed} failed")
        
    except Exception as e:
        logger.error(f"❌ Reklama error: {e}")
        await update.message.reply_text(f"❌ Xato: {str(e)}")
    
    return ConversationHandler.END

# ================= CANCEL =================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi")
    return ConversationHandler.END

# ================= HELP =================
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("👋 Assalomu alaikum!")
        return
    
    help_text = """
👑 ADMIN KOMANDALARI
━━━━━━━━━━━━━━
/start - Boshlash
/admin - Admin panel
/stats - Statistika
/reklama - Reklama yuborish
/help - Yordam
/cancel - Bekor qilish
"""
    
    await update.message.reply_text(help_text)

# ================= ERROR HANDLER =================
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"❌ Error: {context.error}")

# ================= MAIN =================
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("help", help_command))
    
    # Conversation handler for reklama
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("reklama", reklama)],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, reklama_photo)],
            TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, reklama_text)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    
    app.add_handler(conv_handler)
    app.add_error_handler(error_handler)
    
    print("✅ Bot ishlayapti...")
    print("📋 Komandalari:")
    print("   /start - Boshlash")
    print("   /admin - Admin panel")
    print("   /stats - Statistika")
    print("   /reklama - Reklama yuborish")
    print("   /help - Yordam")
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()