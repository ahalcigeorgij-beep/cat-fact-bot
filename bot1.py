"""Лабораторная работа №4. Телеграм-бот «Интересные факты о кошках»."""

import json
import os
import telebot
import requests

# Замените на ваш токен от BotFather
TOKEN = '9191706884:AAG_CTrarPXy0AxMDN5Exnyu7a6XeVA7IXY'
bot = telebot.TeleBot(TOKEN)

# Файл для сохранения настроек пользователей (демонстрация работы с файлами)
SETTINGS_FILE = 'user_settings.json'


def load_settings() -> dict:
    """Загружает настройки из JSON-файла."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as file:
                return json.load(file)
        except json.JSONDecodeError:
            return {}
    return {}


def save_settings(settings: dict) -> None:
    """Сохраняет настройки в JSON-файл."""
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as file:
        json.dump(settings, file, ensure_ascii=False, indent=4)


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    """Приветствие и инструкция."""
    text = (
        "Привет! Я бот, который знает всё о кошках. 🐱\n\n"
        "Команды:\n"
        "🐾 /fact — получить случайный факт о кошках\n"
        "💾 /setname [Имя] — сохранить имя в настройках\n"
        "📖 /getname — показать сохраненное имя"
    )
    bot.reply_to(message, text)


@bot.message_handler(commands=['fact'])
def get_cat_fact(message):
    """Получает случайный факт из API."""
    bot.send_chat_action(message.chat.id, 'typing')

    try:
        # Запрос к стабильному API кошачьих фактов
        url = "https://catfact.ninja/fact"
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Проверка на ошибки (404, 500 и т.д.)

        data = response.json()
        fact = data.get('fact', 'Не удалось получить факт.')

        bot.reply_to(message, f"🐈 <b>Факт о кошках:</b>\n\n{fact}", parse_mode='HTML')

    except requests.exceptions.RequestException as error:
        bot.reply_to(message, f"⚠️ Ошибка сети. Не удалось получить факт:\n{error}")
    except Exception as error:
        bot.reply_to(message, f"⚠️ Непредвиденная ошибка: {error}")


@bot.message_handler(commands=['setname'])
def set_name(message):
    """Сохраняет имя пользователя в файл настроек."""
    try:
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            bot.reply_to(message, "Напиши имя после команды. Пример: <code>/setname Георгий</code>", parse_mode='HTML')
            return

        name = parts[1].strip()
        user_id = str(message.from_user.id)

        settings = load_settings()
        settings[user_id] = {"saved_name": name}
        save_settings(settings)

        bot.reply_to(message, f"✅ Настройка сохранена! Твое имя: {name}")
    except Exception as error:
        bot.reply_to(message, f"⚠️ Ошибка при сохранении: {error}")


@bot.message_handler(commands=['getname'])
def get_name(message):
    """Показывает сохраненное имя."""
    user_id = str(message.from_user.id)
    settings = load_settings()

    name = settings.get(user_id, {}).get("saved_name")

    if name:
        bot.reply_to(message, f"📖 Из файла настроек: твое имя — {name}")
    else:
        bot.reply_to(message, "Ты еще не сохранил имя. Используй <code>/setname [Имя]</code>.", parse_mode='HTML')


@bot.message_handler(content_types=['text'])
def handle_unknown(message):
    """Ответ на любой другой текст."""
    # Если это неизвестная команда (начинается с /), игнорируем
    if message.text.startswith('/'):
        return

    bot.reply_to(message, "Я понимаю только команды. Напиши /fact, чтобы получить факт о кошке! 🐾")


if __name__ == '__main__':
    print("Бот запущен...")
    bot.polling(none_stop=True)