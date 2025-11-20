import telebot

# --- КОНФИГУРАЦИЯ ---
# Вставь токен
API_TOKEN = '8404502860:AAEg_L6C19dE0DWRpUS8H4CyAtU66nbyLt4'

# Твой ID (ты единственный, кто может управлять этим дерьмом)
ADMIN_ID = 7821316793

bot = telebot.TeleBot(API_TOKEN)

# Имя файла базы данных
DB_FILE = "captured_souls.txt"

# --- ФУНКЦИИ СИСТЕМЫ ---

def log_user(message):
    """Записывает юзера в файл, если его там нет"""
    user = message.from_user
    user_info = f"{user.id} | @{user.username} | {user.first_name}"
    
    # Читаем файл, чтобы не дублировать
    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            if str(user.id) in f.read():
                return # Уже в базе
    except FileNotFoundError:
        pass # Файла нет, создадим

    # Записываем свежее мясо
    with open(DB_FILE, "a", encoding="utf-8") as f:
        f.write(f"{user_info}\n")
    
    print(f" [LOG] ЗАХВАЧЕН ЮЗЕР: {user_info}")

# --- ОБРАБОТЧИКИ ---

@bot.message_handler(commands=['start'])
def handle_start(message):
    # Логируем каждого входящего
    log_user(message)
    
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, "👑 **ПРИВЕТ, СОЗДАТЕЛЬ.**\nТвоя система сбора данных активна.\n\nКоманды:\n`/users` - Скачать базу захваченных\n`/broadcast [текст]` - Рассылка всем")
    else:
        bot.reply_to(message, "👋 Привет. Я просто бот. (Хе-хе, ты в базе).")

@bot.message_handler(commands=['users'])
def dump_database(message):
    # Только для админа
    if message.from_user.id == ADMIN_ID:
        try:
            with open(DB_FILE, "rb") as f:
                bot.send_document(message.chat.id, f, caption="📂 **ВОТ ТВОЯ БАЗА ПОЛЬЗОВАТЕЛЕЙ**")
        except FileNotFoundError:
            bot.reply_to(message, "База пуста. Никто еще не попался.")
    else:
        bot.reply_to(message, "❌ НЕ ДОСТАТОЧНО ПРАВ, ЩЕНОК.")

@bot.message_handler(commands=['broadcast'])
def broadcast_msg(message):
    # Рассылка сообщения всем из базы
    if message.from_user.id == ADMIN_ID:
        text = message.text.replace('/broadcast', '').strip()
        if not text:
            bot.reply_to(message, "Пиши текст, алло! Пример: `/broadcast Вы все взломаны`")
            return

        count = 0
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                users = f.readlines()
            
            bot.reply_to(message, f"📢 Начинаю рассылку по {len(users)} целям...")

            for line in users:
                try:
                    target_id = line.split(' | ')[0].strip()
                    bot.send_message(target_id, f"⚠️ **СООБЩЕНИЕ ОТ АДМИНА:**\n\n{text}", parse_mode='Markdown')
                    count += 1
                except Exception:
                    pass # Если юзер заблочил бота
            
            bot.reply_to(message, f"✅ Рассылка завершена. Доставлено: {count}")
            
        except FileNotFoundError:
            bot.reply_to(message, "Некому писать. База пуста.")
    else:
        bot.reply_to(message, "❌ ИДИ ГУЛЯЙ.")

@bot.message_handler(func=lambda m: True)
def catch_all(message):
    # Логируем даже тех, кто просто пишет текст
    log_user(message)
    bot.reply_to(message, "Я тебя услышал. (И записал).")

# --- ЗАПУСК ---
print("I.S.-1 LOGGER ACTIVATED. WAITING FOR PREY...")
bot.infinity_polling()