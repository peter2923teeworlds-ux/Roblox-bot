import os
import telebot
import sqlite3
from flask import Flask, request

TOKEN = os.environ["BOT_TOKEN"]
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

con = sqlite3.connect("bot.db", check_same_thread=False)
cur = con.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS users(tg_id INTEGER PRIMARY KEY, tg_username TEXT, roblox TEXT)")
cur.execute("CREATE TABLE IF NOT EXISTS friends(u INTEGER, f INTEGER, PRIMARY KEY(u,f))")
con.commit()

@app.route('/' + TOKEN, methods=['POST'])
def webhook():
    update = telebot.types.Update.de_json(request.stream.read().decode('utf-8'))
    bot.process_new_updates([update])
    return '', 200

@app.route('/')
def index():
    return 'Бот работает!'

@bot.message_handler(commands=['start'])
def start(m):
    cur.execute("INSERT OR IGNORE INTO users(tg_id,tg_username) VALUES(?,?)", (m.from_user.id, m.from_user.username or "no"))
    con.commit()
    bot.reply_to(m, "👋 Привет! Я бот друзей Roblox.\n\n⚠️ Если бот долго не отвечал, первое сообщение может идти 30-50 секунд (он 'просыпается'). Дальше — мгновенно.\n\n/link ник - привязать Roblox\n/addfriend @ник - добавить друга\n/friends - список")

@bot.message_handler(commands=['link'])
def link(m):
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        return bot.reply_to(m, "Пример: /link CoolGamer123")
    cur.execute("UPDATE users SET roblox=? WHERE tg_id=?", (parts[1], m.from_user.id))
    con.commit()
    bot.reply_to(m, f"✅ Привязан: {parts[1]}")

@bot.message_handler(commands=['addfriend'])
def addf(m):
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        return bot.reply_to(m, "Пример: /addfriend ivanov")
    u = parts[1].replace("@", "")
    cur.execute("SELECT tg_id FROM users WHERE tg_username=?", (u,))
    f = cur.fetchone()
    if not f:
        return bot.reply_to(m, f"😔 @{u} ещё не писал боту /start")
    try:
        cur.execute("INSERT INTO friends(u,f) VALUES(?,?)", (m.from_user.id, f[0]))
        con.commit()
        bot.reply_to(m, f"🎉 @{u} в друзьях!")
    except:
        bot.reply_to(m, "⚠️ Уже друзья")

@bot.message_handler(commands=['friends'])
def fr(m):
    cur.execute("SELECT tg_username,roblox FROM users WHERE tg_id IN (SELECT f FROM friends WHERE u=?)", (m.from_user.id,))
    rows = cur.fetchall()
    if not rows:
        return bot.reply_to(m, "Друзей нет. /addfriend @ник")
    t = "👥 Друзья:\n"
    for u, r in rows:
        t += f"👤 @{u or 'no'} {('('+r+')') if r else ''}\n"
    bot.reply_to(m, t)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
