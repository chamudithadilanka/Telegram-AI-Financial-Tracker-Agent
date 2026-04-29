# telegram_bot.py — Finance Tracker Telegram Bot

import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from finance import chat

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Private conversation history per user
# Key = user_id (string), Value = list of message dicts
user_histories = {}

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ── /start command ────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name
    await update.message.reply_text(
        f"👋 Hi {name}! I am your personal Finance Tracker.\n\n"
        f"Here is what you can tell me:\n\n"
        f"💰 My salary is $1500\n"
        f"🛒 I spent $50 on groceries at Keells\n"
        f"🏠 Paid rent $900\n"
        f"❓ How much do I have left?\n"
        f"📊 Show my spending breakdown\n\n"
        f"Your data is 100% private — only you can see it!\n"
        f"Type /help anytime to see this again."
    )


# ── /help command ─────────────────────────────────────────────
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 How to use Finance Tracker:\n\n"
        "SET SALARY:\n"
        "  My salary is $3000\n"
        "  I earn $2500 per month\n\n"
        "LOG EXPENSES:\n"
        "  Paid rent $900\n"
        "  Spent $67 on groceries\n"
        "  Netflix $15.99\n"
        "  Grabbed lunch for $12\n\n"
        "CHECK BALANCE:\n"
        "  How much do I have left?\n"
        "  What is my remaining budget?\n\n"
        "VIEW BREAKDOWN:\n"
        "  Show my spending summary\n"
        "  Where am I spending the most?\n\n"
        "Type /reset to clear your history"
    )


# ── /reset command ────────────────────────────────────────────
async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_histories[user_id] = []
    await update.message.reply_text(
        "✅ Conversation reset! Your expense data in the "
        "database is still saved. Just start chatting again."
    )


# ── Handle all text messages ──────────────────────────────────
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id   = str(update.effective_user.id)
    user_name = update.effective_user.first_name
    user_text = update.message.text

    logger.info(f"Message from {user_name} ({user_id}): {user_text}")

    # Show typing indicator while AI is thinking
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    try:
        # Get this user's private conversation history
        history = user_histories.get(user_id, [])

        # Get AI reply — passes user_id so each user has private DB data
        reply = chat(user_text, history, user_id=user_id)

        # Save updated history (keep last 20 messages only)
        history.append({"role": "user",      "content": user_text})
        history.append({"role": "assistant", "content": reply})
        user_histories[user_id] = history[-20:]

        await update.message.reply_text(reply)
        logger.info(f"Replied to {user_name} ({user_id})")

    except Exception as e:
        logger.error(f"Error for user {user_id}: {e}")
        await update.message.reply_text(
            "Sorry, something went wrong. Please try again in a moment."
        )


# ── Handle non-text messages ──────────────────────────────────
async def handle_unsupported(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Sorry, I can only understand text messages. "
        "Please type your message."
    )


# ── Main ──────────────────────────────────────────────────────
def main():
    if not TELEGRAM_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN not found in .env file!")

    print("🤖 Starting Finance Tracker Telegram Bot...")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Register command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help",  help_command))
    app.add_handler(CommandHandler("reset", reset))

    # Handle text messages
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_message
    ))

    # Handle photos, stickers, voice etc.
    app.add_handler(MessageHandler(
        ~filters.TEXT,
        handle_unsupported
    ))

    print("✅ Bot is running!")
    print("Open Telegram and search your bot to start chatting.")
    print("Press Ctrl+C to stop.\n")

    # Polling mode — works locally and on Railway
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
