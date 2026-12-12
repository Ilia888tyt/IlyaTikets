import os
import logging
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ConversationHandler, ContextTypes, filters
)

BOT_TOKEN = "9211110829:AAFu6OSPt7EXAXm6jVHwZmuc5PE7i2951oA"

CHOOSING_TYPE, REG_NUMBER, BOARD_NUMBER, QUANTITY = range(4)

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

MONTHS = ['января','февраля','марта','апреля','мая','июня',
          'июля','августа','сентября','октября','ноября','декабря']

def get_auto_date():
    now = datetime.now() + timedelta(hours=1)
    return f"{now.day} {MONTHS[now.month-1]} {now.year}г. до {now.strftime('%H:%M')}"


def generate_tram_html(reg: str, board: str, date: str, qty: int) -> str:
    price = 46 * qty
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Мои билеты</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}}
body{{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Helvetica,Arial,sans-serif;background:#fff;color:#000;min-height:100vh;-webkit-font-smoothing:antialiased}}
.status-bar{{display:flex;justify-content:space-between;align-items:center;padding:14px 22px 6px;background:linear-gradient(180deg,#9ec9e8 0%,#c5e0f4 60%,#e8f4fb 100%);font-size:15px;font-weight:600;height:44px}}
.status-right{{display:flex;align-items:center;gap:6px;font-size:13px}}
.signal-bars{{display:flex;align-items:flex-end;gap:1.5px;height:11px}}
.signal-bars i{{display:block;width:3px;background:#000;border-radius:.5px}}
.signal-bars i:nth-child(1){{height:3.5px}}.signal-bars i:nth-child(2){{height:5.5px}}.signal-bars i:nth-child(3){{height:7.5px}}.signal-bars i:nth-child(4){{height:10px}}
.battery{{width:22px;height:11px;border:1.2px solid #000;border-radius:2.5px;position:relative;margin-left:2px}}
.battery::after{{content:'';position:absolute;right:-3px;top:3px;width:1.5px;height:4px;background:#000;border-radius:0 1px 1px 0}}
.battery-level{{position:absolute;left:1.5px;top:1.5px;bottom:1.5px;width:70%;background:#000;border-radius:1px}}
.header{{background:linear-gradient(180deg,#e8f4fb 0%,#f7fbfe 100%);padding:4px 16px 18px;text-align:center;position:relative}}
.header-title{{font-size:17px;font-weight:600}}.header-subtitle{{font-size:12px;color:#8e8e93;margin-top:1px}}
.nav-btn{{position:absolute;top:2px;width:36px;height:36px;display:flex;align-items:center;justify-content:center;background:none;border:none;color:#007aff;font-size:28px;font-weight:300;line-height:1}}
.back-btn{{left:8px;font-size:32px}}.refresh-btn{{right:8px;font-size:22px}}
.content{{background:#fff;padding:8px 0 40px}}
.timer-card{{margin:12px 16px 24px;background:#f2f2f7;border-radius:16px;padding:32px 16px 28px;text-align:center;position:relative}}
.timer-card::before{{content:'';position:absolute;top:-6px;left:12px;right:12px;height:12px;background:radial-gradient(circle,#fff 4px,transparent 4.5px);background-size:14px 12px;background-repeat:repeat-x}}
.timer-title{{font-size:17px;color:#8e8e93;margin-bottom:18px}}
.timer-row{{display:flex;justify-content:center;align-items:flex-start;gap:4px}}
.timer-block{{display:flex;flex-direction:column;align-items:center}}
.digits{{display:flex;gap:3px}}
.digit{{width:34px;height:42px;background:#fff;border-radius:7px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:500;color:#3a3a3c;box-shadow:0 .5px 1px rgba(0,0,0,.08);font-variant-numeric:tabular-nums}}
.timer-label{{font-size:11px;color:#8e8e93;margin-top:7px}}
.colon{{font-size:24px;font-weight:500;color:#aeaeb2;padding-top:6px;margin:0 1px}}
.section-title{{font-size:22px;font-weight:700;padding:4px 16px 12px}}
.detail-list{{padding:0 16px}}
.detail-row{{display:flex;align-items:flex-start;padding:13px 0;border-bottom:.5px solid #e5e5ea}}
.detail-row:last-child{{border-bottom:none}}
.icon-wrap{{width:28px;height:28px;margin-right:14px;flex-shrink:0;display:flex;align-items:center;justify-content:center;margin-top:1px}}
.icon-q{{width:20px;height:20px;border:1.6px solid #8e8e93;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:600;color:#8e8e93}}
.icon-bus{{width:20px;height:14px;border:1.6px solid #8e8e93;border-radius:2px;position:relative}}
.icon-bus::before{{content:'';position:absolute;top:3px;left:2px;right:2px;height:1.3px;background:#8e8e93}}
.icon-wheel{{width:20px;height:20px;border:1.8px solid #8e8e93;border-radius:50%;position:relative}}
.icon-wheel::before{{content:'';position:absolute;top:50%;left:50%;width:7px;height:7px;border:1.6px solid #8e8e93;border-radius:50%;transform:translate(-50%,-50%)}}
.icon-wheel::after{{content:'';position:absolute;top:2px;left:50%;width:1.6px;height:6px;background:#8e8e93;transform:translateX(-50%)}}
.icon-clock{{width:20px;height:20px;border:1.7px solid #8e8e93;border-radius:50%;position:relative}}
.icon-clock::before{{content:'';position:absolute;top:4px;left:50%;width:1.5px;height:6px;background:#8e8e93;transform:translateX(-50%);border-radius:1px}}
.icon-clock::after{{content:'';position:absolute;top:9px;left:50%;width:5px;height:1.5px;background:#8e8e93;transform-origin:left center;transform:rotate(45deg);border-radius:1px}}
.icon-arrows{{width:16px;height:20px;position:relative}}
.icon-arrows::before,.icon-arrows::after{{content:'';position:absolute;left:50%;width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;transform:translateX(-50%)}}
.icon-arrows::before{{top:1px;border-bottom:6px solid #8e8e93}}
.icon-arrows::after{{bottom:1px;border-top:6px solid #8e8e93}}
.icon-ticket{{width:20px;height:14px;border:1.6px solid #8e8e93;border-radius:2px;position:relative}}
.icon-ticket::before{{content:'';position:absolute;left:-1.5px;top:50%;width:5px;height:5px;background:#fff;border:1.6px solid #8e8e93;border-radius:50%;transform:translateY(-50%)}}
.icon-ticket::after{{content:'';position:absolute;right:-1.5px;top:50%;width:5px;height:5px;background:#fff;border:1.6px solid #8e8e93;border-radius:50%;transform:translateY(-50%)}}
.detail-text{{flex:1}}.detail-label{{font-size:13px;color:#8e8e93;margin-bottom:1px}}.detail-value{{font-size:16px}}
.cost-section{{margin-top:28px;padding:0 16px}}.cost-title{{font-size:22px;font-weight:700;margin-bottom:14px}}
.total-box{{background:#f2f2f7;border-radius:12px;padding:15px 18px;display:flex;justify-content:space-between;align-items:center}}
.total-label{{font-size:16px}}.total-price{{font-size:17px;font-weight:600}}
</style>
</head>
<body>
<div class="status-bar"><div id="statusTime">16:14</div><div class="status-right"><div class="signal-bars"><i></i><i></i><i></i><i></i></div><span style="margin-left:2px">LTE</span><div class="battery"><div class="battery-level"></div></div></div></div>
<div class="header"><button class="nav-btn back-btn">‹</button><div class="header-title">Мои билеты</div><div class="header-subtitle">Указано местное время</div><button class="nav-btn refresh-btn">↻</button></div>
<div class="content">
<div class="timer-card"><div class="timer-title" id="timerTitle">Осталось времени</div>
<div class="timer-row">
<div class="timer-block"><div class="digits"><div class="digit" id="d1">5</div><div class="digit" id="d2">9</div></div><div class="timer-label">мин</div></div>
<div class="colon">:</div>
<div class="timer-block"><div class="digits"><div class="digit" id="d3">5</div><div class="digit" id="d4">9</div></div><div class="timer-label">сек</div></div>
<div class="colon">:</div>
<div class="timer-block"><div class="digits"><div class="digit" id="d5">9</div><div class="digit" id="d6">9</div></div><div class="timer-label">мс</div></div>
</div></div>
<div class="section-title">Детали</div>
<div class="detail-list">
<div class="detail-row"><div class="icon-wrap"><div class="icon-q">?</div></div><div class="detail-text"><div class="detail-label">Регистрационный номер</div><div class="detail-value">{reg}</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-bus"></div></div><div class="detail-text"><div class="detail-label">Бортовой номер</div><div class="detail-value">№{board}</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-wheel"></div></div><div class="detail-text"><div class="detail-label">Перевозчик</div><div class="detail-value">МУП Горэлектротранспорт</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-clock"></div></div><div class="detail-text"><div class="detail-label">Действует до</div><div class="detail-value">{date}</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-arrows"></div></div><div class="detail-text"><div class="detail-label">Направление</div><div class="detail-value">В одну сторону</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-ticket"></div></div><div class="detail-text"><div class="detail-label">Количество билетов</div><div class="detail-value">{qty}</div></div></div>
</div>
<div class="cost-section"><div class="cost-title">Стоимость заказа</div>
<div class="total-box"><span class="total-label">Итого</span><span class="total-price">{price}₽</span></div></div>
</div>
<script>
const TOTAL_MS=60*60*1000,start=Date.now();
function pad(n){{return n.toString().padStart(2,"0")}}
function updateStatus(){{const n=new Date();document.getElementById("statusTime").textContent=pad(n.getHours())+":"+pad(n.getMinutes())}}
function updateTimer(){{const left=Math.max(0,TOTAL_MS-(Date.now()-start));if(left<=0){{document.getElementById("timerTitle").textContent="Срок действия истёк";["d1","d2","d3","d4","d5","d6"].forEach(id=>document.getElementById(id).textContent="0");return}}const mins=Math.floor(left/60000),secs=Math.floor((left%60000)/1000),ms=Math.floor((left%1000)/10);document.getElementById("d1").textContent=Math.floor(mins/10);document.getElementById("d2").textContent=mins%10;document.getElementById("d3").textContent=Math.floor(secs/10);document.getElementById("d4").textContent=secs%10;document.getElementById("d5").textContent=Math.floor(ms/10);document.getElementById("d6").textContent=ms%10}}
setInterval(updateTimer,25);setInterval(updateStatus,1000);updateTimer();updateStatus();
</script>
</body></html>'''


def generate_bus_html(reg: str, date: str, qty: int) -> str:
    price = 46 * qty
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Мои билеты</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}}
body{{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Helvetica,Arial,sans-serif;background:#fff;color:#000;min-height:100vh;-webkit-font-smoothing:antialiased}}
.status-bar{{display:flex;justify-content:space-between;align-items:center;padding:14px 22px 6px;background:linear-gradient(180deg,#9ec9e8 0%,#c5e0f4 60%,#e8f4fb 100%);font-size:15px;font-weight:600;height:44px}}
.status-right{{display:flex;align-items:center;gap:6px;font-size:13px}}
.signal-bars{{display:flex;align-items:flex-end;gap:1.5px;height:11px}}
.signal-bars i{{display:block;width:3px;background:#000;border-radius:.5px}}
.signal-bars i:nth-child(1){{height:3.5px}}.signal-bars i:nth-child(2){{height:5.5px}}.signal-bars i:nth-child(3){{height:7.5px}}.signal-bars i:nth-child(4){{height:10px}}
.battery{{width:22px;height:11px;border:1.2px solid #000;border-radius:2.5px;position:relative;margin-left:2px}}
.battery::after{{content:'';position:absolute;right:-3px;top:3px;width:1.5px;height:4px;background:#000;border-radius:0 1px 1px 0}}
.battery-level{{position:absolute;left:1.5px;top:1.5px;bottom:1.5px;width:70%;background:#000;border-radius:1px}}
.header{{background:linear-gradient(180deg,#e8f4fb 0%,#f7fbfe 100%);padding:4px 16px 18px;text-align:center;position:relative}}
.header-title{{font-size:17px;font-weight:600}}.header-subtitle{{font-size:12px;color:#8e8e93;margin-top:1px}}
.nav-btn{{position:absolute;top:2px;width:36px;height:36px;display:flex;align-items:center;justify-content:center;background:none;border:none;color:#007aff;font-size:28px;font-weight:300;line-height:1}}
.back-btn{{left:8px;font-size:32px}}.refresh-btn{{right:8px;font-size:22px}}
.content{{background:#fff;padding:8px 0 40px}}
.timer-card{{margin:12px 16px 24px;background:#f2f2f7;border-radius:14px;padding:32px 16px 28px;text-align:center}}
.timer-title{{font-size:17px;color:#8e8e93;margin-bottom:18px}}
.timer-row{{display:flex;justify-content:center;align-items:flex-start;gap:4px}}
.timer-block{{display:flex;flex-direction:column;align-items:center}}
.digits{{display:flex;gap:3px}}
.digit{{width:34px;height:42px;background:#fff;border-radius:7px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:500;color:#3a3a3c;box-shadow:0 .5px 1px rgba(0,0,0,.08);font-variant-numeric:tabular-nums}}
.timer-label{{font-size:11px;color:#8e8e93;margin-top:7px}}
.colon{{font-size:24px;font-weight:500;color:#aeaeb2;padding-top:6px;margin:0 1px}}
.section-title{{font-size:22px;font-weight:700;padding:4px 16px 12px}}
.detail-list{{padding:0 16px}}
.detail-row{{display:flex;align-items:flex-start;padding:13px 0;border-bottom:.5px solid #e5e5ea}}
.detail-row:last-child{{border-bottom:none}}
.icon-wrap{{width:28px;height:28px;margin-right:14px;flex-shrink:0;display:flex;align-items:center;justify-content:center;margin-top:1px}}
.icon-doc{{width:16px;height:20px;border:1.6px solid #8e8e93;border-radius:2px;position:relative}}
.icon-doc::before{{content:'';position:absolute;top:4px;left:3px;right:3px;height:1.4px;background:#8e8e93;box-shadow:0 3.5px 0 #8e8e93,0 7px 0 #8e8e93}}
.icon-q{{width:20px;height:20px;border:1.6px solid #8e8e93;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:600;color:#8e8e93}}
.icon-bus{{width:22px;height:14px;border:1.6px solid #8e8e93;border-radius:3px;position:relative}}
.icon-bus::before{{content:'';position:absolute;top:3px;left:2px;right:2px;height:1.3px;background:#8e8e93}}
.icon-wheel{{width:20px;height:20px;border:1.8px solid #8e8e93;border-radius:50%;position:relative}}
.icon-wheel::before{{content:'';position:absolute;top:50%;left:50%;width:7px;height:7px;border:1.6px solid #8e8e93;border-radius:50%;transform:translate(-50%,-50%)}}
.icon-wheel::after{{content:'';position:absolute;top:2px;left:50%;width:1.6px;height:6px;background:#8e8e93;transform:translateX(-50%)}}
.icon-clock{{width:20px;height:20px;border:1.7px solid #8e8e93;border-radius:50%;position:relative}}
.icon-clock::before{{content:'';position:absolute;top:4px;left:50%;width:1.5px;height:6px;background:#8e8e93;transform:translateX(-50%);border-radius:1px}}
.icon-clock::after{{content:'';position:absolute;top:9px;left:50%;width:5px;height:1.5px;background:#8e8e93;transform-origin:left center;transform:rotate(45deg);border-radius:1px}}
.icon-arrows{{width:16px;height:20px;position:relative}}
.icon-arrows::before,.icon-arrows::after{{content:'';position:absolute;left:50%;width:0;height:0;border-left:5px solid transparent;border-right:5px solid transparent;transform:translateX(-50%)}}
.icon-arrows::before{{top:1px;border-bottom:6px solid #8e8e93}}
.icon-arrows::after{{bottom:1px;border-top:6px solid #8e8e93}}
.icon-ticket{{width:20px;height:14px;border:1.6px solid #8e8e93;border-radius:2px;position:relative}}
.icon-ticket::before{{content:'';position:absolute;left:-1.5px;top:50%;width:5px;height:5px;background:#fff;border:1.6px solid #8e8e93;border-radius:50%;transform:translateY(-50%)}}
.icon-ticket::after{{content:'';position:absolute;right:-1.5px;top:50%;width:5px;height:5px;background:#fff;border:1.6px solid #8e8e93;border-radius:50%;transform:translateY(-50%)}}
.detail-text{{flex:1}}.detail-label{{font-size:13px;color:#8e8e93;margin-bottom:1px}}.detail-value{{font-size:16px}}
.cost-section{{margin-top:28px;padding:0 16px}}.cost-title{{font-size:22px;font-weight:700;margin-bottom:14px}}
.total-box{{background:#f2f2f7;border-radius:12px;padding:15px 18px;display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}}
.total-label{{font-size:16px}}.total-price{{font-size:17px;font-weight:600}}
.action-row{{background:#f2f2f7;border-radius:12px;padding:15px 18px;margin-bottom:10px;font-size:16px;border:none;width:100%;text-align:left}}
.buy-more-btn{{margin-top:10px;background:#f2f2f7;border-radius:12px;padding:15px;text-align:center;font-size:16px;border:none;width:100%}}
</style>
</head>
<body>
<div class="status-bar"><div id="statusTime">12:08</div><div class="status-right"><div class="signal-bars"><i></i><i></i><i></i><i></i></div><span style="margin-left:2px">LTE</span><div class="battery"><div class="battery-level"></div></div></div></div>
<div class="header"><button class="nav-btn back-btn">‹</button><div class="header-title">Мои билеты</div><div class="header-subtitle">Указано местное время</div><button class="nav-btn refresh-btn">↻</button></div>
<div class="content">
<div class="timer-card"><div class="timer-title" id="timerTitle">Осталось времени</div>
<div class="timer-row">
<div class="timer-block"><div class="digits"><div class="digit" id="d1">5</div><div class="digit" id="d2">9</div></div><div class="timer-label">мин</div></div>
<div class="colon">:</div>
<div class="timer-block"><div class="digits"><div class="digit" id="d3">5</div><div class="digit" id="d4">9</div></div><div class="timer-label">сек</div></div>
<div class="colon">:</div>
<div class="timer-block"><div class="digits"><div class="digit" id="d5">9</div><div class="digit" id="d6">9</div></div><div class="timer-label">мс</div></div>
</div></div>
<div class="section-title">Детали</div>
<div class="detail-list">
<div class="detail-row"><div class="icon-wrap"><div class="icon-doc"></div></div><div class="detail-text"><div class="detail-label">Серия и номер</div><div class="detail-value">50 357862</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-q">?</div></div><div class="detail-text"><div class="detail-label">Регистрационный номер</div><div class="detail-value">{reg}</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-bus"></div></div><div class="detail-text"><div class="detail-label">Бортовой номер</div><div class="detail-value">№1468</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-wheel"></div></div><div class="detail-text"><div class="detail-label">Перевозчик</div><div class="detail-value">Нижнекамское ПАТП</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-clock"></div></div><div class="detail-text"><div class="detail-label">Действует до</div><div class="detail-value">{date}</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-arrows"></div></div><div class="detail-text"><div class="detail-label">Направление</div><div class="detail-value">В одну сторону</div></div></div>
<div class="detail-row"><div class="icon-wrap"><div class="icon-ticket"></div></div><div class="detail-text"><div class="detail-label">Количество билетов</div><div class="detail-value">{qty}</div></div></div>
</div>
<div class="cost-section"><div class="cost-title">Стоимость заказа</div>
<div class="total-box"><span class="total-label">Итого</span><span class="total-price">{price}₽</span></div>
<button class="action-row">Получить чек</button>
<button class="action-row">Обратиться в поддержку</button>
<button class="buy-more-btn">+ Купить ещё</button>
</div></div>
<script>
const TOTAL_MS=60*60*1000,start=Date.now();
function pad(n){{return n.toString().padStart(2,"0")}}
function updateStatus(){{const n=new Date();document.getElementById("statusTime").textContent=pad(n.getHours())+":"+pad(n.getMinutes())}}
function updateTimer(){{const left=Math.max(0,TOTAL_MS-(Date.now()-start));if(left<=0){{document.getElementById("timerTitle").textContent="Срок действия истёк";["d1","d2","d3","d4","d5","d6"].forEach(id=>document.getElementById(id).textContent="0");return}}const mins=Math.floor(left/60000),secs=Math.floor((left%60000)/1000),ms=Math.floor((left%1000)/10);document.getElementById("d1").textContent=Math.floor(mins/10);document.getElementById("d2").textContent=mins%10;document.getElementById("d3").textContent=Math.floor(secs/10);document.getElementById("d4").textContent=secs%10;document.getElementById("d5").textContent=Math.floor(ms/10);document.getElementById("d6").textContent=ms%10}}
setInterval(updateTimer,25);setInterval(updateStatus,1000);updateTimer();updateStatus();
</script>
</body></html>'''


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [["Трамвай", "Автобус"]]
    await update.message.reply_text(
        "Привет! На чём едете?",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return CHOOSING_TYPE


async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "трамвай" in text:
        context.user_data['type'] = 'tram'
        await update.message.reply_text(
            "Напишите бортовой номер (например 116):\n\nРегистрационный будет ТМ0 + этот номер.",
            reply_markup=ReplyKeyboardRemove()
        )
        return BOARD_NUMBER
    elif "автобус" in text:
        context.user_data['type'] = 'bus'
        await update.message.reply_text(
            "Напишите регистрационный номер (например Р509КА716):",
            reply_markup=ReplyKeyboardRemove()
        )
        return REG_NUMBER
    else:
        await update.message.reply_text("Выберите Трамвай или Автобус")
        return CHOOSING_TYPE


async def get_board(update: Update, context: ContextTypes.DEFAULT_TYPE):
    board = update.message.text.strip().replace("№", "")
    context.user_data['board'] = board
    context.user_data['reg'] = 'ТМ0' + board
    await update.message.reply_text("Сколько билетов? (просто число):")
    return QUANTITY


async def get_reg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['reg'] = update.message.text.strip()
    await update.message.reply_text("Сколько билетов? (просто число):")
    return QUANTITY


async def get_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        qty = max(1, int(update.message.text.strip()))
    except:
        qty = 1

    date = get_auto_date()
    await update.message.reply_text("Генерирую билет...")

    if context.user_data['type'] == 'tram':
        html = generate_tram_html(
            context.user_data['reg'],
            context.user_data['board'],
            date,
            qty
        )
        filename = "tram_ticket.html"
    else:
        html = generate_bus_html(
            context.user_data['reg'],
            date,
            qty
        )
        filename = "bus_ticket.html"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(html)

    await update.message.reply_document(
        document=open(filename, "rb"),
        filename=filename,
        caption=f"Готово!\nДействует до: {date}\nОткрой файл в Safari."
    )
    os.remove(filename)

    await update.message.reply_text("Напиши /start чтобы сделать ещё один.")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Отменено.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_type)],
            BOARD_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_board)],
            REG_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_reg)],
            QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_quantity)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv)
    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
