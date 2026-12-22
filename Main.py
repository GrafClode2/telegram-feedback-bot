from Config import TOKEN, Request1, Request2, Request3, CHAT_ID
import telebot
import time
from requests.exceptions import ReadTimeout, ConnectionError
from Cleanup import start_cleanup, delete_message_later, delete_if_inactive, start_activity_cleanup

bot = telebot.TeleBot(TOKEN)

user_command_timers = {}
last_user_activity = {}

command_cooldowns = {
    '/start': 30,
    'text': 30
}

start_cleanup(user_command_timers)
start_activity_cleanup(last_user_activity, timeout=120, interval=60)


@bot.message_handler(content_types=['text'])
def handle_message(message):
    user_id = message.from_user.id
    text = message.text.strip()
    current_time = time.time()
    last_user_activity[user_id] = current_time

    if user_id not in user_command_timers:
        user_command_timers[user_id] = {}

    if text == '/start':
        command_type = '/start'
    else:
        command_type = 'text'

    last_time = user_command_timers[user_id].get(command_type, 0)
    cooldown = command_cooldowns.get(command_type, 30)

    if current_time - last_time > cooldown:
        if text == '/start':
            sent_msg = bot.send_message(user_id, Request1)
            delete_message_later(bot, message.chat.id, message.message_id, 0)
            delete_if_inactive(bot, user_id, sent_msg, last_user_activity, delay=15)
        else:
            bot.copy_message(chat_id=CHAT_ID, from_chat_id=message.chat.id, message_id=message.message_id)
            sent_msg = bot.send_message(user_id, Request2)
            delete_message_later(bot, message.chat.id, message.message_id, 8)
            delete_if_inactive(bot, user_id, sent_msg, last_user_activity, delay=10)
        user_command_timers[user_id][command_type] = current_time
    else:
        sent_msg = bot.send_message(user_id, Request3)
        delete_if_inactive(bot, user_id, sent_msg, last_user_activity, delay=5)


while True:
    try:
        bot.polling(none_stop=True, interval=0, timeout=60, long_polling_timeout=60)
    except ReadTimeout:
        print("[WARNING] Read timeout. Retrying in 15 seconds...")
        time.sleep(15)
    except ConnectionError:
        print("[WARNING] Connection error. Retrying in 15 seconds...")
        time.sleep(15)
    except Exception as e:
        print(f"[ERROR] Unexpected exception: {e}")
        time.sleep(15)