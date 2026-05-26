import requests
import os
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY")

# Track user language preference
user_languages = {}

def get_lang(user_id):
    return user_languages.get(user_id, "ru")

def main_menu(lang="ru"):
    if lang == "ru":
        keyboard = [
            [KeyboardButton("🌤 Погода"), KeyboardButton("📅 Прогноз на 5 дней")],
            [KeyboardButton("🇬🇧 English"), KeyboardButton("❓ Помощь")]
        ]
    else:
        keyboard = [
            [KeyboardButton("🌤 Weather"), KeyboardButton("📅 5-Day Forecast")],
            [KeyboardButton("🇷🇺 Русский"), KeyboardButton("❓ Help")]
        ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    lang = get_lang(user_id)
    if lang == "ru":
        text = (
            "👋 Привет! Я бот погоды.\n\n"
            "Просто напиши название города и я покажу текущую погоду.\n\n"
            "🌍 Например: *Москва* или *Лондон*"
        )
    else:
        text = (
            "👋 Hello! I'm a weather bot.\n\n"
            "Just type any city name and I'll show you the current weather.\n\n"
            "🌍 Example: *Moscow* or *London*"
        )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu(lang))

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    lang = get_lang(user_id)
    if lang == "ru":
        text = (
            "❓ *Помощь*\n\n"
            "🌤 *Погода* — текущая погода в городе\n"
            "📅 *Прогноз на 5 дней* — прогноз на следующие 5 дней\n\n"
            "Просто напиши название любого города!\n"
            "Например: Москва, Казань, Дубай, Лондон"
        )
    else:
        text = (
            "❓ *Help*\n\n"
            "🌤 *Weather* — current weather for a city\n"
            "📅 *5-Day Forecast* — forecast for next 5 days\n\n"
            "Just type any city name!\n"
            "Example: Moscow, London, Dubai"
        )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu(lang))

def get_weather_data(city, lang="ru"):
    api_lang = "ru" if lang == "ru" else "en"
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang={api_lang}"
    return requests.get(url).json()

def get_forecast_data(city, lang="ru"):
    api_lang = "ru" if lang == "ru" else "en"
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_API_KEY}&units=metric&lang={api_lang}&cnt=40"
    return requests.get(url).json()

def format_weather(data, lang):
    if data["cod"] != 200:
        return "❌ Город не найден. Попробуй ещё раз!" if lang == "ru" else "❌ City not found. Try again!"
    
    city = data["name"]
    country = data["sys"]["country"]
    temp = round(data["main"]["temp"])
    feels_like = round(data["main"]["feels_like"])
    description = data["weather"][0]["description"].capitalize()
    humidity = data["main"]["humidity"]
    wind = data["wind"]["speed"]
    
    # Weather emoji based on condition
    condition = data["weather"][0]["main"]
    emoji = {"Clear": "☀️", "Clouds": "☁️", "Rain": "🌧", "Snow": "❄️", 
             "Thunderstorm": "⛈", "Drizzle": "🌦", "Mist": "🌫"}.get(condition, "🌤")
    
    if lang == "ru":
        return (
            f"{emoji} *{city}, {country}*\n\n"
            f"🌡 Температура: *{temp}°C* (ощущается как {feels_like}°C)\n"
            f"☁️ {description}\n"
            f"💧 Влажность: {humidity}%\n"
            f"💨 Ветер: {wind} м/с"
        )
    else:
        return (
            f"{emoji} *{city}, {country}*\n\n"
            f"🌡 Temperature: *{temp}°C* (feels like {feels_like}°C)\n"
            f"☁️ {description}\n"
            f"💧 Humidity: {humidity}%\n"
            f"💨 Wind: {wind} m/s"
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text
    lang = get_lang(user_id)

    # Language switch
    if text == "🇬🇧 English":
        user_languages[user_id] = "en"
        await update.message.reply_text("Language switched to English 🇬🇧", reply_markup=main_menu("en"))
        return
    
    if text == "🇷🇺 Русский":
        user_languages[user_id] = "ru"
        await update.message.reply_text("Язык изменён на русский 🇷🇺", reply_markup=main_menu("ru"))
        return

    # Help button
    if text in ["❓ Помощь", "❓ Help"]:
        await help_command(update, context)
        return

    # Weather prompt buttons
    if text in ["🌤 Погода", "🌤 Weather"]:
        msg = "Напиши название города 🌍" if lang == "ru" else "Type a city name 🌍"
        await update.message.reply_text(msg)
        context.user_data["mode"] = "weather"
        return

    if text in ["📅 Прогноз на 5 дней", "📅 5-Day Forecast"]:
        msg = "Напиши название города для прогноза 🌍" if lang == "ru" else "Type a city name for forecast 🌍"
        await update.message.reply_text(msg)
        context.user_data["mode"] = "forecast"
        return

    # Get weather or forecast
    mode = context.user_data.get("mode", "weather")
    city = text

    if mode == "forecast":
       data = get_forecast_data(city, lang)
       if data["cod"] != "200":
        reply = "❌ Город не найден. Попробуй ещё раз!" if lang == "ru" else "❌ City not found. Try again!"
       else:
        city_name = data["city"]["name"]
        country = data["city"]["country"]
        title = "📅 Прогноз на 5 дней" if lang == "ru" else "📅 5-Day Forecast"
        reply = f"{title} — *{city_name}, {country}*\n\n"
        
        seen_days = []
        for item in data["list"]:
            day = item["dt_txt"][:10]
            if day not in seen_days:
                seen_days.append(day)
                temp_max = round(item["main"]["temp_max"])
                temp_min = round(item["main"]["temp_min"])
                desc = item["weather"][0]["description"].capitalize()
                condition = item["weather"][0]["main"]
                emoji = {"Clear": "☀️", "Clouds": "☁️", "Rain": "🌧", "Snow": "❄️",
                         "Thunderstorm": "⛈", "Drizzle": "🌦", "Mist": "🌫"}.get(condition, "🌤")
                reply += f"{emoji} *{day}*\n🌡 {temp_min}°C — {temp_max}°C | {desc}\n\n"
            if len(seen_days) == 5:
                break
        context.user_data["mode"] = "weather"

    await update.message.reply_text(reply, parse_mode="Markdown", reply_markup=main_menu(lang))

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(MessageHandler(filters.TEXT, handle_message))

print("Weather bot v2.0 is running...")
app.run_polling()