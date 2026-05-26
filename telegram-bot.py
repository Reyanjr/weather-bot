import requests
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8337759322:AAHHPwwS2q6wwit7LGl3TAtl8V3b1zCHPFY"
WEATHER_API_KEY = "d863c84a93fe9a31a91df4bb1fb09a44"

# The menu buttons
def main_menu():
    keyboard = [
        [KeyboardButton("🌤 Get Weather"), KeyboardButton("❓ Help")],
        [KeyboardButton("ℹ️ About")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Weather Bot!\nSend me any city name to get the weather.",
        reply_markup=main_menu()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Weather Bot Help*\n\n"
        "Just type any city name and I'll show you:\n"
        "🌡 Temperature\n"
        "☁️ Weather conditions\n"
        "💧 Humidity\n\n"
        "Examples:\n"
        "• Moscow\n"
        "• London\n"
        "• Dubai\n\n"
        "Try it now — send me a city!",
        parse_mode="Markdown"
    )

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Weather Bot v1.0\n"
        "Built with Python & Telegram API\n"
        "Get weather for any city instantly!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "❓ Help":
        await help_command(update, context)
        return
    
    if text == "ℹ️ About":
        await about(update, context)
        return
    
    if text == "🌤 Get Weather":
        await update.message.reply_text("Send me a city name!")
        return

    # Otherwise treat it as a city name
    city = text
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    
    response = requests.get(url)
    data = response.json()
    
    if data["cod"] == 200:
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        description = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]
        
        reply = (
            f"🌍 {city.title()}\n"
            f"🌡 Temperature: {temp}°C (feels like {feels_like}°C)\n"
            f"☁️ {description.capitalize()}\n"
            f"💧 Humidity: {humidity}%"
        )
    else:
        reply = "❌ City not found. Try again!"
    
    await update.message.reply_text(reply)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(MessageHandler(filters.TEXT, handle_message))

print("Weather bot is running...")
app.run_polling()