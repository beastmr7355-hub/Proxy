# ai_bot_owner_iKnow.py
import telebot
from telebot import types
import openai

# -------- CONFIG -------- #
TOKEN = "8323299936:AAGTK381WN1a8RY9-e7_9W03be_PwPx2lkc"
OWNER_ID = 8338744161  # Apna Telegram numeric ID
OPENAI_API_KEY = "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"

bot = telebot.TeleBot(TOKEN)
openai.api_key = OPENAI_API_KEY

personal_welcome = "Hello! Main aapka personal AI assistant hoon ❤️"
gc_welcome = "Welcome {name}! I know hamesha yahan hai 😊"

bot_gcs = []
bot_users = []

# -------- GPT AI REPLY -------- #
def generate_reply(user_text):
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role":"system", "content":"You are a friendly and polite AI Telegram assistant named 'I know'."},
                {"role":"user", "content": user_text}
            ],
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except:
        return "Sorry, thoda busy hoon. Baad me reply karunga 😅"

# -------- WELCOME -------- #
@bot.message_handler(content_types=['new_chat_members'])
def new_member_welcome(message):
    if message.chat.id not in bot_gcs:
        bot_gcs.append(message.chat.id)
    for user in message.new_chat_members:
        bot.send_message(message.chat.id, gc_welcome.format(name=user.first_name))

# -------- REPLY DM & GC -------- #
@bot.message_handler(func=lambda m: True)
def reply_messages(message):
    if message.from_user.id not in bot_users:
        bot_users.append(message.from_user.id)

    text = message.text.strip() if message.text else ""
    text_lower = text.lower()

    # Owner info commands removed
    # ------------------------------

    # Check "i know"
    if "i know" in text_lower:
        # Agar sirf "i know" hai
        if text_lower.replace("i know","").strip() == "":
            bot.reply_to(message, "Haan! Main yahan hoon 😊")
            return
        else:
            # Extra text ke sath → GPT reply
            text = text_lower.replace("i know","").strip()

    # Generate AI reply
    if text:
        reply = generate_reply(text)
        bot.reply_to(message, reply)

# -------- OWNER-ONLY COMMANDS -------- #
def is_owner(user_id):
    return user_id == OWNER_ID

@bot.message_handler(commands=['help'])
def help_command(message):
    help_text = f"""
I know Bot Commands:

/help - Show this message
/broadcast <msg> - Broadcast message (owner only)
/setwelcome <msg> - Personal welcome message (owner only)
/gcwelcome <msg> - Group welcome message (owner only)
/users - Show users & GCs (owner only)
"""
    bot.send_message(message.chat.id, help_text)

@bot.message_handler(commands=['broadcast'])
def broadcast_command(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "Sirf owner hi broadcast kar sakta hai 😇")
        return
    msg = message.text.replace("/broadcast","").strip()
    if msg:
        for user_id in bot_users:
            try:
                bot.send_message(user_id, f"📢 Broadcast: {msg}")
            except:
                pass
        bot.send_message(message.chat.id, "Broadcast bhej diya ✅")
    else:
        bot.reply_to(message, "Message daalein broadcast ke liye!")

@bot.message_handler(commands=['setwelcome'])
def set_personal_welcome(message):
    global personal_welcome
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "Sirf owner hi set kar sakta hai 😇")
        return
    msg = message.text.replace("/setwelcome","").strip()
    if msg:
        personal_welcome = msg
        bot.reply_to(message, "Personal welcome message set ✅")
    else:
        bot.reply_to(message, "Message daalein!")

@bot.message_handler(commands=['gcwelcome'])
def set_gc_welcome(message):
    global gc_welcome
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "Sirf owner hi set kar sakta hai 😇")
        return
    msg = message.text.replace("/gcwelcome","").strip()
    if msg:
        gc_welcome = msg
        bot.reply_to(message, "GC welcome message set ✅")
    else:
        bot.reply_to(message, "Message daalein!")

@bot.message_handler(commands=['users'])
def show_users(message):
    if not is_owner(message.from_user.id):
        bot.reply_to(message, "Sirf owner hi dekh sakta hai 😇")
        return
    bot.send_message(message.chat.id, f"Users: {len(bot_users)}\nGCs: {len(bot_gcs)}")

# -------- RUN BOT -------- #
bot.infinity_polling()