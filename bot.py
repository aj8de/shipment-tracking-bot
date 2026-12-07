
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Shipment Tracking Assistant!\n\n"
        "Send /help to see available commands."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Available commands:\n\n"
        "/start - Start the bot\n"
        "/help - Show available commands\n\n"
        "You can also upload a Word delivery list (.docx)."
    )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document
    filename = document.file_name or "delivery_list.docx"

    if not filename.lower().endswith(".docx"):
        await update.message.reply_text(
            "Please upload a Word document in .docx format."
        )
        return

    telegram_file = await document.get_file()

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    safe_filename = f"{timestamp}_{unique_id}.docx"
    save_path = UPLOAD_DIR / safe_filename

    await telegram_file.download_to_drive(custom_path=save_path)

    await update.message.reply_text(
        f"Document received successfully!\n\n"
        f"Original filename: {filename}\n"
        f"Saved as: {safe_filename}\n\n"
        "Your document has been archived."
    )


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError("Telegram bot token not found.")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(
        MessageHandler(filters.Document.ALL, handle_document)
    )

    print("Shipment Tracking Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
