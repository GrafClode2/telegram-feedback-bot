import time
import threading

COMMAND_TIMEOUT = 120
CLEANUP_INTERVAL = 60


def start_cleanup(user_command_timers):
    def cleanup_loop():
        while True:
            current_time = time.time()
            to_delete = []
            for user_id, commands in user_command_timers.items():
                if all(current_time - t > COMMAND_TIMEOUT for t in commands.values()):
                    to_delete.append(user_id)

            for user_id in to_delete:
                del user_command_timers[user_id]

            time.sleep(CLEANUP_INTERVAL)

    cleanup_thread = threading.Thread(target=cleanup_loop, daemon=True)
    cleanup_thread.start()


def start_activity_cleanup(last_user_activity, timeout=120, interval=60):
    def cleanup_loop():
        while True:
            current_time = time.time()
            to_delete = [user_id for user_id, last_time in last_user_activity.items()
                         if current_time - last_time > timeout]

            for user_id in to_delete:
                del last_user_activity[user_id]

            time.sleep(interval)

    threading.Thread(target=cleanup_loop, daemon=True).start()


def delete_message_later(bot, chat_id, message_id, delay):
    def delete():
        try:
            bot.delete_message(chat_id, message_id)
        except Exception as e:

    threading.Timer(delay, delete).start()


def delete_if_inactive(bot, user_id, sent_msg, last_user_activity, delay=60):
    def check_and_delete():
        time.sleep(delay)
        if time.time() - last_user_activity.get(user_id, 0) >= delay:
            try:
                bot.delete_message(sent_msg.chat.id, sent_msg.message_id)
            except Exception as e:

    threading.Thread(target=check_and_delete, daemon=True).start()