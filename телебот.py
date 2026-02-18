import logging
import psycopg2
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ConversationHandler,
    CallbackContext,
)
import re
import bcrypt

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

USERNAME, ROLE, GROUP, PHONE, PASSWORD, EMAIL, CONFIRM, CODE = range(8)

VALID_GROUPS_QUERY = 'SELECT group_number FROM "group"'
ADMIN_CHAT_ID = 671727901

def connect_db():
    return psycopg2.connect(
        host="localhost",
        database="bot_registration",
        user="postgres",
        password="1105"
    )

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def start(update: Update, context: CallbackContext) -> int:
    await update.message.reply_text("Привет! Для начала регистрации введите ваше имя пользователя:")
    return USERNAME

async def username(update: Update, context: CallbackContext) -> int:
    username = update.message.text.strip()
    if not re.match(r"^[А-Яа-яЁё\s\-]+$", username):
        await update.message.reply_text("Некорректное имя пользователя! Укажите имя, используя только буквы русского алфавита.")
        return USERNAME
    context.user_data['username'] = username

    reply_keyboard = [['Студент', 'Преподаватель', 'Администрация']]
    await update.message.reply_text(
        "Теперь выберите вашу роль:",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True)
    )
    return ROLE

async def role(update: Update, context: CallbackContext) -> int:
    role = update.message.text.strip().lower()
    if role not in ['студент', 'преподаватель', 'администрация']:
        await update.message.reply_text("Некорректная роль! Выберите одну из: студент, преподаватель, администрация.")
        return ROLE
    context.user_data['role'] = role

    if role == 'студент':
        await update.message.reply_text("Введите номер вашей группы:")
        return GROUP
    else:
        await update.message.reply_text("Введите код для подтверждения роли (для преподавателя и администрации).")
        return CODE

async def group(update: Update, context: CallbackContext) -> int:
    group = update.message.text.strip()

    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(VALID_GROUPS_QUERY)
        valid_groups = {row[0] for row in cursor.fetchall()}
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Ошибка при получении данных групп: {e}")
        await update.message.reply_text("Произошла ошибка при проверке номера группы. Попробуйте позже.")
        return ConversationHandler.END

    if group not in valid_groups:
        await update.message.reply_text("Неверный номер группы! Укажите корректный номер группы.")
        return GROUP

    context.user_data['group'] = group
    await update.message.reply_text("Введите ваш номер телефона:")
    return PHONE

async def phone(update: Update, context: CallbackContext) -> int:
    phone = update.message.text.strip()
    if not re.match(r"^\+?\d{10,15}$", phone):
        await update.message.reply_text("Неверный номер телефона! Укажите номер в формате +77012345678.")
        return PHONE
    context.user_data['phone'] = phone

    name_parts = context.user_data['username'].split()
    if len(name_parts) >= 2:
        login = f"{name_parts[0].lower()}.{name_parts[1].lower()}{phone[-4:]}"
    else:
        login = f"{name_parts[0].lower()}{phone[-4:]}"
    context.user_data['login'] = login

    logger.info(f"Генерация логина: {login}")
    await update.message.reply_text(f"Ваш логин автоматически создан: {login}. Теперь придумайте пароль (не менее 8 символов):")
    return PASSWORD

async def password(update: Update, context: CallbackContext) -> int:
    password = update.message.text.strip()
    if len(password) < 8:
        await update.message.reply_text("Пароль слишком короткий! Укажите пароль длиной не менее 8 символов.")
        return PASSWORD
    context.user_data['password'] = hash_password(password)
    await update.message.reply_text("Введите вашу почту:")
    return EMAIL

async def email(update: Update, context: CallbackContext) -> int:
    email = update.message.text.strip()
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        await update.message.reply_text("Неверный формат почты. Укажите корректный email.")
        return EMAIL

    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM users WHERE email = %s OR login = %s OR phone = %s", 
                       (email, context.user_data['login'], context.user_data['phone']))
        if cursor.fetchone():
            await update.message.reply_text("Этот email, логин или номер телефона уже зарегистрированы. Попробуйте другой.")
            cursor.close()
            conn.close()
            return EMAIL
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Ошибка при проверке email/логина/телефона: {e}")
        await update.message.reply_text("Произошла ошибка. Попробуйте позже.")
        return ConversationHandler.END

    context.user_data['email'] = email

    await update.message.reply_text(
        f"Проверьте введенные данные:\n"
        f"Имя пользователя: {context.user_data['username']}\n"
        f"Роль: {context.user_data['role']}\n"
        f"Группа: {context.user_data.get('group', 'Не указана')}\n"
        f"Телефон: {context.user_data['phone']}\n"
        f"Email: {context.user_data['email']}\n"
        f"Логин: {context.user_data['login']}\n"
        "\nЕсли всё верно, отправьте 'Да'. Для исправления введите 'Нет'."
    )
    return CONFIRM

async def confirm(update: Update, context: CallbackContext) -> int:
    choice = update.message.text.strip().lower()
    
    if choice == 'да':
        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(""" 
                INSERT INTO users (username, role, group_number, phone, login, password, email) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                context.user_data['username'], context.user_data['role'], context.user_data.get('group'),
                context.user_data['phone'], context.user_data['login'], context.user_data['password'],
                context.user_data['email']
            ))

            conn.commit()
            cursor.close()
            conn.close()

            await notify_admin(context, context.user_data)
            await update.message.reply_text("Регистрация завершена успешно!")
            return ConversationHandler.END
        except Exception as e:
            logger.error(f"Ошибка при сохранении данных: {e}")
            await update.message.reply_text("Произошла ошибка при регистрации. Попробуйте позже.")
            return ConversationHandler.END
    elif choice == 'нет':
        await update.message.reply_text("Регистрация отменена. Начните заново с команды /start.")
        return ConversationHandler.END
    else:
        await update.message.reply_text("Введите 'Да' или 'Нет'.")
        return CONFIRM

async def code(update: Update, context: CallbackContext) -> int:
    role = context.user_data['role']
    if role == 'преподаватель':
        correct_code = '1234'
    elif role == 'администрация':
        correct_code = '4567'
    else:
        await update.message.reply_text("Роль не определена.")
        return ConversationHandler.END

    code = update.message.text.strip()
    if code == correct_code:
        await update.message.reply_text("Код подтвержден! Подтвердите данные, отправив 'Да' или 'Нет'.")
        return CONFIRM
    else:
        await update.message.reply_text("Неверный код. Попробуйте снова.")
        return CODE

async def notify_admin(context: CallbackContext, user_data: dict):
    message = (
        f"Новый пользователь зарегистрирован:\n"
        f"Имя пользователя: {user_data['username']}\n"
        f"Роль: {user_data['role']}\n"
        f"Телефон: {user_data['phone']}\n"
        f"Email: {user_data['email']}"
    )
    await context.bot.send_message(ADMIN_CHAT_ID, message)

async def cancel(update: Update, context: CallbackContext) -> int:
    await update.message.reply_text("Регистрация отменена.")
    return ConversationHandler.END

def main():
    application = Application.builder().token("8017299005:AAHAvPhZ61H1GH5us3x0v_Aq9VdeuzBYh3E").build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, username)],
            ROLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, role)],
            GROUP: [MessageHandler(filters.TEXT & ~filters.COMMAND, group)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, phone)],
            PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, password)],
            EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, email)],
            CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, code)],
            CONFIRM: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    application.add_handler(conv_handler)
    application.run_polling()

if __name__ == '__main__':
    main()
