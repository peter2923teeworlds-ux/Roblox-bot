import os, traceback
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
print("DB ready", flush=True)

@app.route('/' + TOKEN, methods=['POST'])
def webhook():
    try:
        update = telebot.types.Update.de_json(request.stream.read().decode('utf-8'))
        print("GOT update:", update.update_id, flush=True)
        bot.process_new_updates([update])
        print("HANDLED ok", flush=True)
        return '', 200
    except Exception as e:
        print("WEBHOOK ERROR:", traceback.format_exc(), flush=True)
        return '', 200

@app.route('/')
def index():
    return 'ok'

@bot.message_handler(commands=['start'])
def start(m):
    print("start handler fired", flush=True)
    cur.execute("INSERT OR IGNORE INTO users(tg_id,tg_username) VALUES(?,?)", (m.from_user.id, m.from_user.username or "no"))
    con.commit()
    bot.reply_to(m, "👋 Привет! Я бот друзей Roblox.\n/link ник | /addfriend @ник | /friends")
    print("reply sent", flush=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000))) 
