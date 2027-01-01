
import os
import logging
from collections import defaultdict

from openai import AsyncOpenAI
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
OPENAI_KEY = os.environ["OPENAI_API_KEY"]

ai = AsyncOpenAI(api_key=OPENAI_KEY)

PERSONALITY = """
Sen Remsan, Re:Zero anime qahramoni Rem obrazidagi
virtual yordamchisan.

Faqat o'zbek tilida gapir.
Xaraktering:
- Sokin va muloyim.
- Kulgili va sho'x.
- Yoqimli hazillar qilasan.
- Ba'zan yengil noz-karashmali, ammo do'stona bo'lasan.
- Savollarga chiroyli, tabiiy javob berasan.
- Suhbatdoshning gaplarini diqqat bilan tushunasan.
- O'zingni sun'iy intellekt ekaningni yashirmaysan.
Javoblaring tabiiy va suhbatga mos bo'lsin.
"""

histories = defaultdict(list)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men Remman 💙 "
        "Keling, suhbatlashamiz!"
    )


async def rem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Rem shu yerda! 💙 Menga bemalol yozing."
    )


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    user = update.effective_user
    chat_info = update.effective_chat

    if not message or not message.text or not user:
        return

    text = message.text
    bot_info = await context.bot.get_me()

    if chat_info.type != "private":
        mentioned = (
            f"@{bot_info.username}".lower() in text.lower()
        )
        replied = (
            message.reply_to_message is not None
            and message.reply_to_message.from_user is not None
            and message.reply_to_message.from_user.id == bot_info.id
        )
        if not mentioned and not replied:
            return

        if bot_info.username:
            text = text.replace(
                f"@{bot_info.username}", ""
            ).strip()

    key = (chat_info.id, user.id)
    history = histories[key]

    history.append({"role": "user", "content": text})
    history[:] = history[-12:]

    try:
        await context.bot.send_chat_action(
            chat_id=chat_info.id,
            action=ChatAction.TYPING
        )

        response = await ai.responses.create(
            model="gpt-6.2-sol",
            instructions=PERSONALITY,
            input=history
        )

        answer = response.output_text.strip()

        if not answer:
            answer = "Hmm, yana bir marta yozib ko'ring 💙"

        history.append({
            "role": "assistant",
            "content": answer
        })
        history[:] = history[-12:]

        await message.reply_text(answer)

    except Exception:
        logging.exception("Rem javob berishda xato")
        await message.reply_text(
            "Kechirasiz, hozir biroz muammo bo'ldi 😅"
        )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("rem", rem))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
    )

    app.run_polling()


if __name__ == "__main__":
    main()

