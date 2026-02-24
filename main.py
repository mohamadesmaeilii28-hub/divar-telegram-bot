from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters
from scrap import convert_txt, divar_search
from config import CITIES, CATEGORIES
import os


Token = os.getenv("Telegram_Token")
CHOOSING_CITY, CHOOSING_CATEGORY, TYPE_QUERY = range(3)


#Start Bot
async def start(update: Update, context:ContextTypes.DEFAULT_TYPE):
    keyboard = [[city]for city in CITIES.keys()]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard = True)
    intro_info = (
        "👋 سلام!\n\n"
        "این ربات میانگین قیمت تقریبی کالاها را از دیوار برای شما محاسبه می‌کند.\n\n"
        "مراحل استفاده:\n"
        "1️⃣ انتخاب شهر\n"
        "2️⃣ انتخاب دسته‌بندی\n"
        "3️⃣ وارد کردن مدل مورد نظر\n\n"
        "بعد از وارد کردن مدل، میانگین قیمت تقریبی برای شما نمایش داده می‌شود.\n\n"
        "👇 برای شروع، شهر مورد نظر را انتخاب کنید:")


    await update.message.reply_text(intro_info,reply_markup = reply_markup)
    return CHOOSING_CITY

#Choose City
async def choose_city(update : Update, context: ContextTypes.DEFAULT_TYPE ):
    city_name = update.message.text
    if city_name not in CITIES:
        await update.message.reply_text("لطفاً از دکمه‌ها انتخاب کنید.")
        return CHOOSING_CITY
    context.user_data["city"] = CITIES[city_name]

    keyboard = [[cat]for cat in CATEGORIES.values()]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard = True)

    await update.message.reply_text(
        "دسته‌بندی را انتخاب کنید:",
        reply_markup = reply_markup
    )
    return CHOOSING_CATEGORY

#Choosing Category
async def choose_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category_name = update.message.text

    selected_key = None
    for key, value in CATEGORIES.items():
        if value == category_name:
            selected_key = key

    if not selected_key:
        await update.message.reply_text("لطفاً از دکمه‌ها انتخاب کنید.")
        return CHOOSING_CATEGORY

    context.user_data["category"] = selected_key

    await update.message.reply_text(
        "مدل مورد نظر را تایپ کنید:",
        reply_markup = ReplyKeyboardRemove()
    )
    return TYPE_QUERY

#Let user types
async def query_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query_text = update.message.text
    city = context.user_data["city"]
    category = context.user_data["category"]

    await update.message.reply_text("در حال بررسی قیمت‌ها...")

    average = divar_search(city, category, query_text)

    if not average:
        await update.message.reply_text("قیمتی یافت نشد.")
    else:
        await update.message.reply_text(f"میانگین قیمت حدودی:\n{average:,} تومان")

    return ConversationHandler.END

#Run the bot

def main():
    app = ApplicationBuilder().token(Token).build()
    conv_handler = ConversationHandler(
        entry_points = [CommandHandler("start", start)],
        states = {CHOOSING_CITY : [
                     MessageHandler(filters.TEXT & ~filters.COMMAND, choose_city)
                      ],
                 CHOOSING_CATEGORY : [
                     MessageHandler(filters.TEXT & ~filters.COMMAND, choose_category)
                 ],
                 TYPE_QUERY : [
                     MessageHandler(filters.TEXT & ~filters.COMMAND , query_type)
                 ],
        },
        fallbacks = [],
    )
    app.add_handler(conv_handler)
    app.run_polling()

if __name__ == "__main__":
    main()