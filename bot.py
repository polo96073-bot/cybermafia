
import telebot
import random
import time

TOKEN = "8878908631:AAHxlALJDFGG_vUVVv-e7McSGAYIgo-SypY"
bot = telebot.TeleBot(TOKEN)

# GAME STATE
game = {
    "chat_id": None,
    "started": False,
    "players": {},   # user_id: name
    "roles": {},
    "alive": {},
    "phase": "lobby",  # lobby, night, day, vote
    "votes": {},
    "mafia_target": None,
    "doctor_save": None,
    "investigation": {}
}

ROLES_TEMPLATE = [
    "Mafia 🔪",
    "Mafia 🔪",
    "Don 👑",
    "Komissar 🕵️",
    "Doktor 💉",
    "Fuqarolik 👤",
    "Fuqarolik 👤",
    "Fuqarolik 👤"
]

def alive_players():
    return [uid for uid in game["players"] if game["alive"].get(uid, False)]

def check_win():
    mafia = [u for u in alive_players() if "Mafia" in game["roles"].get(u, "")]
    town = [u for u in alive_players() if "Mafia" not in game["roles"].get(u, "")]
    if len(mafia) == 0:
        bot.send_message(game["chat_id"], "🏆 Fuqarolar yutdi!")
        reset_game()
    elif len(mafia) >= len(town):
        bot.send_message(game["chat_id"], "🔪 Mafiya yutdi!")
        reset_game()

def reset_game():
    game.update({
        "chat_id": None,
        "started": False,
        "players": {},
        "roles": {},
        "alive": {},
        "phase": "lobby",
        "votes": {},
        "mafia_target": None,
        "doctor_save": None,
        "investigation": {}
    })

@bot.message_handler(commands=['start'])
def start(m):
    bot.send_message(m.chat.id, "🎮 Mafia bot tayyor!\n/join - qo‘shilish\n/startgame - start")

@bot.message_handler(commands=['join'])
def join(m):
    if game["started"]:
        bot.send_message(m.chat.id, "❌ O‘yin ketmoqda")
        return

    uid = m.from_user.id
    game["players"][uid] = m.from_user.first_name
    game["alive"][uid] = True

    bot.send_message(m.chat.id, f"✅ {m.from_user.first_name} qo‘shildi")

@bot.message_handler(commands=['startgame'])
def startgame(m):
    if len(game["players"]) < 5:
        bot.send_message(m.chat.id, "❌ Kam odam")
        return

    game["chat_id"] = m.chat.id
    game["started"] = True
    game["phase"] = "night"

    roles = ROLES_TEMPLATE[:]
    random.shuffle(roles)

    ids = list(game["players"].keys())
    random.shuffle(ids)

    for i, uid in enumerate(ids):
        game["roles"][uid] = roles[i]

    for uid, role in game["roles"].items():
        bot.send_message(uid, f"🎭 Rol: {role}")

    bot.send_message(m.chat.id, "🌙 Tun boshlandi! Mafia tanlayapti...")

    night_phase()

def night_phase():
    game["phase"] = "night"
    game["mafia_target"] = None
    game["doctor_save"] = None

@bot.message_handler(commands=['kill'])
def mafia_kill(m):
    if game["phase"] != "night":
        return

    if "Mafia" not in game["roles"].get(m.from_user.id, ""):
        return

    try:
        target = int(m.text.split()[1])
        game["mafia_target"] = target
        bot.send_message(game["chat_id"], "🔪 Target tanlandi")
    except:
        pass

@bot.message_handler(commands=['save'])
def doctor_save(m):
    if game["phase"] != "night":
        return

    if game["roles"].get(m.from_user.id) != "Doktor 💉":
        return

    try:
        target = int(m.text.split()[1])
        game["doctor_save"] = target
        bot.send_message(game["chat_id"], "💉 Doktor tanladi")
    except:
        pass

@bot.message_handler(commands=['check'])
def komissar_check(m):
    if game["roles"].get(m.from_user.id) != "Komissar 🕵️":
        return

    try:
        target = int(m.text.split()[1])
        role = game["roles"].get(target, "unknown")
        bot.send_message(m.chat.id, f"🔍 Natija: {role}")
    except:
        pass

@bot.message_handler(commands=['endnight'])
def end_night(m):
    if m.chat.id != game["chat_id"]:
        return

    if game["mafia_target"] and game["mafia_target"] != game["doctor_save"]:
        game["alive"][game["mafia_target"]] = False
        bot.send_message(game["chat_id"], "☠️ Bir o‘yinchi o‘ldi")

    game["phase"] = "day"
    bot.send_message(game["chat_id"], "☀️ Kun boshlandi! Munozara va voting")

    check_win()

@bot.message_handler(commands=['vote'])
def vote(m):
    if game["phase"] != "day":
        return

    try:
        target = int(m.text.split()[1])
        game["votes"][target] = game["votes"].get(target, 0) + 1
        bot.send_message(m.chat.id, "🗳 Vote qabul qilindi")
    except:
        pass

@bot.message_handler(commands=['endvote'])
def end_vote(m):
    if game["phase"] != "day":
        return

    if not game["votes"]:
        return

    target = max(game["votes"], key=game["votes"].get)
    game["alive"][target] = False

    bot.send_message(game["chat_id"], f"🚫 O‘yinchi chiqarildi: {game['players'][target]}")

    game["votes"] = {}
    night_phase()
    bot.send_message(game["chat_id"], "🌙 Yangi tun")

    check_win()

print("Bot running...")
bot.polling(none_stop=True)
