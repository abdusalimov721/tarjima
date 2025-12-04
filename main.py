import telebot
from deep_translator import GoogleTranslator
from langdetect import detect
from gtts import gTTS
import tempfile
import os
import re

BOT_TOKEN = "8568932953:AAHqj6OY_HEkkgwpeTdTWOtKKxse1hYpqQc"
bot = telebot.TeleBot(BOT_TOKEN)

UZ = "uz"
RU = "ru"

# Ruscha harflar aniqlash
def is_russian_text(text):
    return bool(re.search(r"[А-Яа-яЁё]", text))

def safe_detect(text):
    """Tilni aniqlash, lekin ruscha bo‘lsa ustunlik beradi."""
    try:
        lang = detect(text)
    except:
        lang = "uz"

    # Agar kirill harflar mavjud bo‘lsa → ruscha
    if is_russian_text(text):
        return "ru"

    return lang

def create_audio(text, lang):
    """Audio yaratish."""
    tts = gTTS(text=text, lang=lang)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    path = tmp.name
    tmp.close()
    tts.save(path)
    return path


@bot.message_handler(content_types=['text'])
def handle(message):
    text = message.text.strip()
    lang = safe_detect(text)

    # -------------------------------
    # 1) RUSCHA matn → O‘ZBEKCHA
    # -------------------------------
    if lang == "ru":
        translated = GoogleTranslator(source="ru", target="uz").translate(text)

        bot.reply_to(
            message,
            f"🌐 Aniqlangan til: *Ruscha*\n"
            f"🇷🇺 → 🇺🇿 *O‘zbekcha tarjima:*\n\n{translated}",
            parse_mode="Markdown"
        )

        # O‘zbekcha audio
        audio_path = create_audio(translated, "uz")
        with open(audio_path, "rb") as f:
            bot.send_audio(message.chat.id, f, caption="🔊 Ovoz (O‘zbekcha)")
        os.remove(audio_path)
        return

    # -------------------------------------
    # 2) Boshqa barcha tillar → RUSCHA
    # -------------------------------------
    translated = GoogleTranslator(source="auto", target="ru").translate(text)

    bot.reply_to(
        message,
        f"🌐 Aniqlangan til: *{lang}*\n"
        f"🌍 → 🇷🇺 *Ruscha tarjima:*\n\n{translated}",
        parse_mode="Markdown"
    )

    # Ruscha audio
    audio_path = create_audio(translated, "ru")
    with open(audio_path, "rb") as f:
        bot.send_audio(message.chat.id, f, caption="🔊 Ovoz (Ruscha)")
    os.remove(audio_path)


@bot.message_handler(commands=['start'])
def start_cmd(message):
    bot.reply_to(
        message,
        "👋 Salom!\n"
        "Men avtomatik tarjimonman.\n\n"
        "🟦 Ruscha matn kiritsangiz → O‘zbekcha tarjima + O‘zbekcha audio.\n"
        "🟩 Boshqa tildagi matn kiritsangiz → Ruscha tarjima + Ruscha audio.",
        parse_mode="Markdown"
    )


print("Bot ishga tushdi...")
bot.infinity_polling()