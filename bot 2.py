import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import telebot
from telebot import types

TOKEN = os.environ["BOT_TOKEN"]        # токен от BotFather
WEBAPP_URL = os.environ["WEBAPP_URL"]  # https-ссылка на мини-приложение
PRICE_RUB = 100

# ---------- ТЕКСТЫ (меняйте под себя) ----------
WELCOME = (
    "Добро пожаловать! 👋\n\n"
    "Здесь вы можете быстро создать свой билет в мини-приложении.\n\n"
    "Нажмите «Начать», чтобы получить доступ, или «Узнать подробности», "
    "чтобы увидеть, как всё работает."
)

DETAILS = (
    "📖 Как это работает\n\n"
    "1. Нажмите «Начать» и оплатите доступ — всего "
    f"{PRICE_RUB} ₽.\n"
    "2. Сразу после оплаты откроется мини-приложение.\n"
    "3. В приложении вы создаёте свой билет за пару минут.\n\n"
    "Здесь потом будет полный гайд: описание, скриншоты и ответы на частые вопросы."
)

PAY_TEXT = (
    f"Доступ к мини-приложению стоит {PRICE_RUB} ₽.\n\n"
    "После оплаты приложение откроется сразу."
)

bot = telebot.TeleBot(TOKEN)

# ---------- «кто оплатил» (хранится в файле) ----------
PAID_FILE = "paid_users.json"
_lock = threading.Lock()


def _load():
    try:
        with open(PAID_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def is_paid(user_id):
    with _lock:
        return user_id in _load()


def set_paid(user_id):
    with _lock:
        s = _load()
        s.add(user_id)
        with open(PAID_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(s), f)


# ---------- клавиатуры ----------
def main_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🚀 Начать", callback_data="start_pay"))
    kb.add(types.InlineKeyboardButton("📖 Узнать подробности", callback_data="details"))
    return kb


def open_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🎫 Открыть приложение", web_app=types.WebAppInfo(WEBAPP_URL)))
    return kb


def find_cover():
    # берём любую картинку из папки бота (jpg/jpeg/png), как бы она ни называлась
    base = os.path.dirname(os.path.abspath(__file__))
    for name in sorted(os.listdir(base)):
        if name.lower().endswith((".jpg", ".jpeg", ".png")):
            return os.path.join(base, name)
    return None


def send_welcome(chat_id):
    cover = find_cover()
    if cover:
        with open(cover, "rb") as photo:
            bot.send_photo(chat_id, photo, caption=WELCOME, reply_markup=main_kb())
    else:
        bot.send_message(chat_id, WELCOME, reply_markup=main_kb())


# ---------- обработчики ----------
@bot.message_handler(commands=["start"])
def on_start(message):
    if is_paid(message.from_user.id):
        bot.send_message(message.chat.id, "С возвращением! Доступ открыт 👇", reply_markup=open_kb())
    else:
        send_welcome(message.chat.id)


@bot.callback_query_handler(func=lambda c: True)
def on_callback(call):
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    user_id = call.from_user.id

    if call.data == "details":
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("🚀 Начать", callback_data="start_pay"))
        bot.send_message(chat_id, DETAILS, reply_markup=kb)

    elif call.data == "start_pay":
        if is_paid(user_id):
            bot.send_message(chat_id, "Доступ уже открыт 👇", reply_markup=open_kb())
            return
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton(f"💳 Оплатить {PRICE_RUB} ₽", callback_data="pay_demo"))
        bot.send_message(chat_id, PAY_TEXT, reply_markup=kb)

    elif call.data == "pay_demo":
        # ТЕСТОВЫЙ РЕЖИМ: настоящую оплату подключим следующим шагом
        set_paid(user_id)
        bot.send_message(
            chat_id,
            "✅ Оплата прошла (тестовый режим). Доступ открыт!\nНажмите кнопку ниже 👇",
            reply_markup=open_kb(),
        )


# ---------- мини веб-сервер, чтобы Render не усыплял бота ----------
class Ping(BaseHTTPRequestHandler):
    def _ok(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        self._ok()
        self.wfile.write(b"ok")

    def do_HEAD(self):
        self._ok()

    def log_message(self, *args):
        pass


def run_server():
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Ping).serve_forever()


threading.Thread(target=run_server, daemon=True).start()
bot.infinity_polling(skip_pending=True)
