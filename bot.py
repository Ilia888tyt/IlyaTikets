import hashlib
import hmac
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, parse_qsl, quote, urlparse

import telebot
from telebot import types

# ---------- НАСТРОЙКИ (задаются в Render → Environment) ----------
TOKEN = os.environ["BOT_TOKEN"]          # токен от BotFather
WEBAPP_URL = os.environ["WEBAPP_URL"]    # https-ссылка на мини-приложение
CHANNEL = "@studGOorg"  # ваш канал
CHANNEL_LINK = "https://t.me/studGOorg"
VPN_URL = "https://t.me/Kovalenkovpn_bot?start=KRAMCHEEV"  # ссылка на кнопку «Наш VPN»
COOP_USERNAME = "StudGOonline"  # куда попадает сообщение о сотрудничестве
COOP_TEXT = "Добрый день, я из бота StudGo. Хотел бы с вами сотрудничать."
COOP_URL = f"https://t.me/{COOP_USERNAME}?text={quote(COOP_TEXT)}"
CHECK_EVERY = int(os.environ.get("CHECK_EVERY", "600"))  # как часто проверять подписку (сек)

# ---------- ТЕКСТЫ (меняйте под себя) ----------
WELCOME = (
    "Добро пожаловать! 👋\n\n"
    "Здесь вы можете быстро создать свой билет в мини-приложении. Это бесплатно.\n\n"
    "Чтобы пользоваться, нужно быть подписанным на наш канал. "
    "Нажмите «Начать» или «Узнать подробности»."
)

DETAILS = (
    "📖 Как это работает\n\n"
    "1. Подпишитесь на наш канал.\n"
    "2. Нажмите «Начать», и откроется мини-приложение.\n"
    "3. В приложении вы создаёте свой билет за пару минут.\n\n"
    "Если отписаться от канала, доступ закроется. Чтобы вернуть его, подпишитесь снова.\n\n"
    "Здесь потом будет полный гайд: описание, скриншоты и ответы на частые вопросы."
)

SUB_TEXT = (
    "🔒 Пользоваться ботом можно только подписавшись на наш Telegram-канал.\n\n"
    "Подпишитесь и нажмите «Я подписался»."
)
NOT_SEEN_TEXT = (
    "❌❌❌ Мы не видим вашу подписку на канал.\n\n"
    "🔴 Пожалуйста, подпишитесь и нажмите «Я подписался» ещё раз."
)
LOST_TEXT = "😕 Вы отписались от канала, поэтому доступ к приложению закрыт.\nПодпишитесь снова, и доступ вернётся."

bot = telebot.TeleBot(TOKEN)

# ---------- кто получил доступ (хранится в файле) ----------
ACCESS_FILE = "access.json"
_lock = threading.Lock()


def _load():
    try:
        with open(ACCESS_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def _save(s):
    with open(ACCESS_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(s), f)


def grant(uid):
    with _lock:
        s = _load()
        s.add(uid)
        _save(s)


def revoke(uid):
    with _lock:
        s = _load()
        s.discard(uid)
        _save(s)


def granted_list():
    with _lock:
        return list(_load())


# ---------- проверка подписки ----------
def is_subscribed(uid):
    """True = подписан, False = не подписан, None = не удалось проверить."""
    try:
        m = bot.get_chat_member(CHANNEL, uid)
        return m.status in ("member", "administrator", "creator")
    except telebot.apihelper.ApiTelegramException as e:
        # пользователь не найден в канале = не подписан
        if "user not found" in str(e).lower() or "participant" in str(e).lower():
            return False
        print("check error:", e)
        return None
    except Exception as e:
        print("check error:", e)
        return None


# ---------- клавиатуры ----------
def main_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🚀 Начать", callback_data="start"))
    kb.add(types.InlineKeyboardButton("📖 Узнать подробности", callback_data="details"))
    if VPN_URL:
        kb.add(types.InlineKeyboardButton("🔒 Наш VPN", url=VPN_URL))
    kb.add(types.InlineKeyboardButton("🤝 Сотрудничество", url=COOP_URL))
    return kb


def open_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🎫 Открыть приложение", web_app=types.WebAppInfo(WEBAPP_URL)))
    return kb


def sub_kb():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📢 Подписаться на канал", url=CHANNEL_LINK))
    kb.add(types.InlineKeyboardButton("✅ Я подписался", callback_data="check"))
    return kb


def find_cover():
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


def try_open(chat_id, uid):
    st = is_subscribed(uid)
    if st is True:
        grant(uid)
        bot.send_message(chat_id, "✅ Доступ открыт! Нажмите кнопку ниже 👇", reply_markup=open_kb())
    else:
        # не подписан (или проверить не удалось): предлагаем подписаться
        revoke(uid)
        bot.send_message(chat_id, SUB_TEXT, reply_markup=sub_kb())


# ---------- обработчики ----------
@bot.message_handler(commands=["start"])
def on_start(message):
    send_welcome(message.chat.id)


@bot.message_handler(commands=["diag"])
def on_diag(message):
    # диагностика: показывает, видит ли бот подписку и в чём ошибка
    try:
        m = bot.get_chat_member(CHANNEL, message.from_user.id)
        bot.send_message(message.chat.id, f"Канал: {CHANNEL}\nВаш статус в канале: {m.status}\nПроверка работает ✅")
    except Exception as e:
        bot.send_message(message.chat.id, f"Канал: {CHANNEL}\nОшибка: {e}")


@bot.callback_query_handler(func=lambda c: True)
def on_callback(call):
    chat_id, uid = call.message.chat.id, call.from_user.id
    if call.data == "details":
        bot.answer_callback_query(call.id)
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("🚀 Начать", callback_data="start"))
        bot.send_message(chat_id, DETAILS, reply_markup=kb)
    elif call.data == "start":
        bot.answer_callback_query(call.id)
        try_open(chat_id, uid)
    elif call.data == "check":
        if is_subscribed(uid) is True:
            bot.answer_callback_query(call.id)
            grant(uid)
            bot.send_message(chat_id, "✅ Подписка найдена! Доступ открыт 👇", reply_markup=open_kb())
        else:
            revoke(uid)
            bot.answer_callback_query(call.id, "❌ Подписка не найдена", show_alert=True)
            try:  # меняем текст того же сообщения, чтобы не копились одинаковые
                bot.edit_message_text(NOT_SEEN_TEXT, chat_id, call.message.message_id, reply_markup=sub_kb())
            except Exception:
                pass


# ---------- фоновая проверка: отписался → доступ закрывается ----------
def watcher():
    while True:
        time.sleep(CHECK_EVERY)
        for uid in granted_list():
            st = is_subscribed(uid)
            if st is False:
                revoke(uid)
                try:
                    bot.send_message(uid, LOST_TEXT, reply_markup=sub_kb())
                except Exception as e:
                    print("notify error:", e)
            time.sleep(0.1)


# ---------- проверка данных, которые Telegram передаёт мини-приложению ----------
def verify_init_data(init_data):
    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        got = pairs.pop("hash", None)
        if not got:
            return None
        dcs = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc, got):
            return None
        if time.time() - int(pairs.get("auth_date", "0")) > 86400:
            return None
        return json.loads(pairs["user"])["id"]
    except Exception:
        return None


# ---------- мини веб-сервер: пинг для Render + API для мини-приложения ----------
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/plain"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

    def do_HEAD(self):
        self._send(200, "ok")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/access":
            init_data = parse_qs(url.query).get("initData", [""])[0]
            uid = verify_init_data(init_data)
            if uid is None:
                return self._send(200, json.dumps({"ok": False, "reason": "bad_data"}), "application/json")
            st = is_subscribed(uid)
            if st is True:
                grant(uid)
                return self._send(200, json.dumps({"ok": True}), "application/json")
            if st is False:
                revoke(uid)
                return self._send(200, json.dumps({"ok": False, "reason": "not_subscribed", "link": CHANNEL_LINK}), "application/json")
            return self._send(200, json.dumps({"ok": False, "reason": "error"}), "application/json")
        self._send(200, "ok")

    def log_message(self, *args):
        pass


def run_server():
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Handler).serve_forever()


threading.Thread(target=run_server, daemon=True).start()
threading.Thread(target=watcher, daemon=True).start()
bot.infinity_polling(skip_pending=True)
