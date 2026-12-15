import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ApplicationBuilder,
    ChatMemberHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.constants import ChatMemberStatus


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Merhaba! Bot aktif ve sohbete hazır.")


async def is_admin(user_id, chat_id, context: ContextTypes.DEFAULT_TYPE):
    try:
        chat_member = await context.bot.get_chat_member(chat_id, user_id)
        return chat_member.status in [
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        ]
    except Exception:
        return False


async def welcome_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = update.chat_member
    if result.new_chat_member.status in [
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.ADMINISTRATOR,
    ] and result.old_chat_member.status not in [
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.ADMINISTRATOR,
    ]:
        new_user = result.new_chat_member.user
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"Hoş geldin {new_user.full_name}!",
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not text:
        return
    await update.message.reply_text(f"Mesajını aldım: {text}")


if name == "main":
    app = ApplicationBuilder().token("9149163048:AAGxvcxGoXypl47NSQ7_FGv4wqQZ-Ja6fSc").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        ChatMemberHandler(welcome_member, ChatMemberHandler.CHAT_MEMBER)
    )
    app.add_handler(
        MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    )

    app.run_polling()
