import telebot
import time
import schedule
import threading
from telegramdb import Database
from mailimap import MailImap
from config import password_bot, token, USERNAME, MAIL_PASS


bot = telebot.TeleBot(token, parse_mode=None)
mail_box = MailImap(USERNAME, MAIL_PASS)
db = Database()

@bot.message_handler(commands=('start'))
def start(message):
    user = message.from_user
    all_users = db.check_users(user)
    if not all_users:
        db.add_user(user)
        bot.send_message(user.id, "Введите пароль: ")
    else:
        bot.send_message(user.id, "Вы уже используете этого бота")

@bot.message_handler(func=lambda m: m.text==password_bot)
def check_password(message):
    user = message.from_user
    all_users = db.check_users(user)
    if not all_users:
        db.add_user(user, True)
    else:
        db.update_check_user(user)
    bot.send_message(user.id, "Пароль верный\nТеперь информация с почты будет приходить сюда")

@bot.message_handler(func=lambda m: m.text)
def get_message(message):
    user = message.from_user
    all_users = db.check_users(user)
    if not all_users:
        db.add_user(user)
        bot.send_message(user.id, "Введите пароль: ")
    else:
        bot.send_message(user.id, "Вы уже получаете информацию в этом боте")

def sent_mail():
    mails = mail_box.get_info_last_mail()
    mail_from_db = db.set_mails(mails)
    message = '\n\n'.join(
        [f'''Отправитель: {i["from"]}\nТема: {i["subject"]}\nДата: {i["date"]}''' for i in mail_from_db]
    )
    users = db.get_check_users()
    for user in users:
        bot.send_message(user[0], message)

def schedule_mail():
    schedule.every(20).minutes.do(sent_mail)
    while True:
        schedule.run_pending()
        time.sleep(1)

thread1 = threading.Thread(target=bot.infinity_polling)
thread2 = threading.Thread(target=schedule_mail)

thread1.start()
thread2.start()

thread1.join()
thread2.join()