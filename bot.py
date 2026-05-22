from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

import sqlite3
import random
import os

from gtts import gTTS

TOKEN = "8659043092:AAGpPd4WgJs40jNInWIsUXjJdhuV_PoNQkQ"

#  DATABASE 

conn = sqlite3.connect(
    "dictionary.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_word TEXT,
    bot_answer TEXT
)
""")

conn.commit()

#  DICTIONARY 

from words import dictionary

# START 

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        ["📖 Сөз аудару", "🧠 Quiz"],
        ["📜 History", "🔊 Voice"],
        ["ℹ Help"]
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Dictionary Bot-қа қош келдің!\n\n"
        "Қазақша сөз жіберіңіз.",
        reply_markup=reply_markup
    )

# HELP 

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "/start - ботты бастау\n"
        "/help - көмек\n"
        "/history - тарих\n"
        "/voice apple - дыбыстау"
    )

#  HISTORY

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):

    cursor.execute(
        "SELECT user_word, bot_answer FROM history ORDER BY id DESC LIMIT 10"
    )

    rows = cursor.fetchall()

    if not rows:

        await update.message.reply_text(
            "📭 Тарих бос"
        )

        return

    text = "📜 Соңғы аудармалар:\n\n"

    for row in rows:
        text += f"{row[0]} ➜ {row[1]}\n"

    await update.message.reply_text(text)

#  VOICE 

async def voice(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if len(context.args) == 0:

        await update.message.reply_text(
            "Мысалы:\n/voice apple"
        )

        return

    word = context.args[0]

    tts = gTTS(
        text=word,
        lang="en"
    )

    filename = "voice.mp3"

    tts.save(filename)

    with open(filename, "rb") as audio:
        await update.message.reply_audio(audio)

    os.remove(filename)

#  UNKNOWN 

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Команда жоқ"
    )

#  MESSAGE HANDLER 

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text.lower().strip()

    # QUIZ START 

    if text == " quiz":

        words = list(dictionary.items())

        kz_word, en_word = random.choice(words)

        context.user_data["quiz_answer"] = kz_word

        await update.message.reply_text(
            f"❓ '{en_word}' сөзінің қазақша аудармасы қандай?"
        )

        return

    # QUIZ CHECK 

    if "quiz_answer" in context.user_data:

        correct_answer = context.user_data["quiz_answer"]

        if text == correct_answer:

            await update.message.reply_text(
                " Дұрыс!"
            )

        else:

            await update.message.reply_text(
                f" Қате.\n"
                f"Дұрыс жауап: {correct_answer}"
            )

        del context.user_data["quiz_answer"]

        return

    # EMPTY MESSAGE 

    if not text:

        await update.message.reply_text(
            "⚠ Бос хабарлама жібермеңіз"
        )

        return

    #  HELP BUTTON 

    if text == "ℹ help":

        await help_command(update, context)

        return

    # HISTORY BUTTON 

    if text == "📜 history":

        await history(update, context)

        return

    # TRANSLATE BUTTON 

    if text == "📖 сөз аудару":

        await update.message.reply_text(
            "✍ Сөз жіберіңіз"
        )

        return

    #  VOICE BUTTON

    if text == "🔊 voice":

        await update.message.reply_text(
            "Мысалы:\n/voice apple"
        )

        return

    # DICTIONARY 

    if text in dictionary:

        answer = dictionary[text]

        await update.message.reply_text(
            f" {text} ➜ {answer}"
        )

        #SAVE HISTORY

        cursor.execute(
            "INSERT INTO history (user_word, bot_answer) VALUES (?, ?)",
            (text, answer)
        )

        conn.commit()

        # AUTO VOICE

        tts = gTTS(
            text=answer,
            lang="en"
        )

        filename = "voice.mp3"

        tts.save(filename)

        with open(filename, "rb") as audio:
            await update.message.reply_audio(audio)

        os.remove(filename)

    else:

        await update.message.reply_text(
            "Сөз табылмады"
        )

#RUN BOT 

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("history", history))
app.add_handler(CommandHandler("voice", voice))

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        message_handler
    )
)

app.add_handler(
    MessageHandler(filters.COMMAND, unknown)
)

print("Bot работает")

app.run_polling()