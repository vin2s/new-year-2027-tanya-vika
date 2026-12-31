"""Новогодний Telegram-бот 2027 для Тани и Вики от папы."""
import os
from pathlib import Path

from dotenv import load_dotenv
import telebot
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    WebAppInfo,
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
WEBAPP_HTML = BASE_DIR / "webapp" / "index.html"

load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
WEBAPP_URL = os.getenv(
    "WEBAPP_URL", "https://vin2s.github.io/new-year-2027-tanya-vika/"
).strip()

if not BOT_TOKEN:
    raise SystemExit(
        "Ошибка: не задан BOT_TOKEN!\n"
        "1. Скопируй .env.example в .env\n"
        "2. Впиши туда токен от @BotFather: BOT_TOKEN=123456:ABC..."
    )

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

SLIDES = {
    1: {
        "file": ASSETS_DIR / "slide_1.jpg",
        "caption": (
            "🎄 <b>С Новым 2027 годом, Таня и Вика!</b> ✨\n\n"
            "Выберите, чьё поздравление открыть первым 👇"
        ),
    },
    2: {
        "file": ASSETS_DIR / "slide_2.jpg",
        "caption": (
            "✨ <b>Для любимой дочки Тани</b> 💖\n\n"
            "Нажми <b>«Далее →»</b>, чтобы открыть финальное поздравление от папы!"
        ),
    },
    3: {
        "file": ASSETS_DIR / "slide_3.jpg",
        "caption": (
            "❄️ <b>Для любимой дочки Вики</b> 💙\n\n"
            "Нажми <b>«Далее →»</b>, чтобы открыть финальное поздравление от папы!"
        ),
    },
    4: {
        "file": ASSETS_DIR / "slide_4.jpg",
        "caption": (
            "🎆 <b>С любовью, ваш папа!</b> 🎄✨\n\n"
            "Счастливого Нового 2027 года, мои дорогие!"
        ),
    },
}

# Кеш file_id для мгновенного переключения слайдов
file_id_cache: dict[str, str] = {}

# Эффект салюта/праздника Telegram (если поддерживается клиентом)
CELEBRATION_EFFECT_ID = "5046509860389126442"


def build_keyboard(slide_num: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(row_width=2)

    if slide_num == 1:
        kb.add(
            InlineKeyboardButton("✨ Для Тани", callback_data="slide:2"),
            InlineKeyboardButton("❄️ Для Вики", callback_data="slide:3"),
        )
        if WEBAPP_URL.startswith("https://"):
            kb.add(
                InlineKeyboardButton(
                    "🎆 Открыть с фейерверками и музыкой",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            )
        kb.add(
            InlineKeyboardButton("🎵 Новогодняя музыка", callback_data="action:music"),
            InlineKeyboardButton("🎆 Салют!", callback_data="action:fireworks"),
        )
        kb.add(
            InlineKeyboardButton(
                "📥 Интерактивная открытка (HTML)", callback_data="action:html"
            )
        )
    elif slide_num in (2, 3):
        kb.add(
            InlineKeyboardButton("← В начало", callback_data="slide:1"),
            InlineKeyboardButton("Далее →", callback_data="slide:4"),
        )
        kb.add(
            InlineKeyboardButton("🎵 Музыка", callback_data="action:music"),
            InlineKeyboardButton("🎆 Салют!", callback_data="action:fireworks"),
        )
    else:
        kb.add(
            InlineKeyboardButton("← На главную (Таня и Вика)", callback_data="slide:1")
        )
        kb.add(
            InlineKeyboardButton("🎆 Ещё салют!", callback_data="action:fireworks"),
            InlineKeyboardButton("🎵 Новогодняя музыка", callback_data="action:music"),
        )
        if WEBAPP_URL.startswith("https://"):
            kb.add(
                InlineKeyboardButton(
                    "🎄 Открыть интерактивную открытку",
                    web_app=WebAppInfo(url=WEBAPP_URL),
                )
            )

    return kb


def send_slide_1(chat_id: int) -> None:
    slide = SLIDES[1]
    kb = build_keyboard(1)
    cached = file_id_cache.get("slide_1")
    if cached:
        bot.send_photo(chat_id, cached, caption=slide["caption"], reply_markup=kb)
        return

    with open(slide["file"], "rb") as photo:
        msg = bot.send_photo(chat_id, photo, caption=slide["caption"], reply_markup=kb)
        if msg.photo:
            file_id_cache["slide_1"] = msg.photo[-1].file_id


@bot.message_handler(commands=["start", "help"])
def handle_start(message):
    send_slide_1(message.chat.id)


@bot.callback_query_handler(func=lambda call: call.data.startswith("slide:"))
def handle_slide_switch(call):
    slide_num = int(call.data.split(":")[1])
    slide = SLIDES.get(slide_num, SLIDES[1])
    cache_key = f"slide_{slide_num}"
    kb = build_keyboard(slide_num)

    bot.answer_callback_query(call.id)

    try:
        cached = file_id_cache.get(cache_key)
        if cached:
            media = InputMediaPhoto(cached, caption=slide["caption"], parse_mode="HTML")
            bot.edit_message_media(
                media=media,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=kb,
            )
        else:
            with open(slide["file"], "rb") as photo:
                media = InputMediaPhoto(photo, caption=slide["caption"], parse_mode="HTML")
                msg = bot.edit_message_media(
                    media=media,
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    reply_markup=kb,
                )
                if getattr(msg, "photo", None):
                    file_id_cache[cache_key] = msg.photo[-1].file_id
    except Exception:
        # Если сообщение нельзя отредактировать, отправляем новым
        with open(slide["file"], "rb") as photo:
            bot.send_photo(
                call.message.chat.id,
                photo,
                caption=slide["caption"],
                reply_markup=kb,
            )


@bot.callback_query_handler(func=lambda call: call.data == "action:music")
def handle_music(call):
    bot.answer_callback_query(call.id, "Включаю новогоднюю музыку 🎵")
    music_path = ASSETS_DIR / "new_year_music.wav"
    if not music_path.exists():
        bot.send_message(call.message.chat.id, "Музыкальный файл не найден.")
        return

    cached = file_id_cache.get("music")
    if cached:
        bot.send_audio(
            call.message.chat.id,
            cached,
            title="Новогодняя шкатулка (Ёлочка + Jingle Bells)",
            performer="С любовью, папа",
        )
        return

    with open(music_path, "rb") as audio:
        msg = bot.send_audio(
            call.message.chat.id,
            audio,
            title="Новогодняя шкатулка (Ёлочка + Jingle Bells)",
            performer="С любовью, папа",
        )
        if msg.audio:
            file_id_cache["music"] = msg.audio.file_id


@bot.callback_query_handler(func=lambda call: call.data == "action:fireworks")
def handle_fireworks(call):
    bot.answer_callback_query(call.id, "Бабах! С Новым годом! 🎆")
    text = "🎆🎇✨ <b>С Новым 2027 годом, Таня и Вика!</b> ✨🎇🎆"
    try:
        bot.send_message(
            call.message.chat.id,
            text,
            message_effect_id=CELEBRATION_EFFECT_ID,
        )
    except Exception:
        bot.send_message(call.message.chat.id, text)


@bot.callback_query_handler(func=lambda call: call.data == "action:html")
def handle_html_download(call):
    bot.answer_callback_query(call.id, "Отправляю интерактивную открытку ✨")
    if not WEBAPP_HTML.exists():
        bot.send_message(call.message.chat.id, "Файл открытки не найден.")
        return

    with open(WEBAPP_HTML, "rb") as doc:
        bot.send_document(
            call.message.chat.id,
            doc,
            visible_file_name="С_Новым_годом_Таня_и_Вика_2027.html",
            caption="🎄 Открой этот файл в браузере — там живые фейерверки, музыка и кнопки для Тани и Вики!",
        )


if __name__ == "__main__":
    print("🎄 Новогодний бот для Тани и Вики запущен! Нажми Ctrl+C для остановки.")
    bot.infinity_polling(skip_pending=True)
