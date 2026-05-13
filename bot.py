from dotenv import load_dotenv
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
from telegram.error import Forbidden, BadRequest


# =========================================
# ЗАГРУЗКА .env
# =========================================
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")


# =========================================
# КАНАЛ ДЛЯ ПРОВЕРКИ ПОДПИСКИ
# =========================================
REQUIRED_CHANNEL = (
    -1003808440892,
    "https://t.me/nikitakuvsh_developer",
    "Моя разработка"
)


# =========================================
# КАНАЛ ПОСЛЕ ПРОВЕРКИ
# =========================================
TARGET_CHANNEL_URL = "https://t.me/+N7eQzc4y5Ek3Yjky"


# =========================================
# КНОПКИ
# =========================================
def subscribe_keyboard():
    _, url, title = REQUIRED_CHANNEL

    buttons = [
        [InlineKeyboardButton(f"📌 Подписаться: {title}", url=url)],
        [InlineKeyboardButton("✅ Проверить подписку", callback_data="check_sub")]
    ]

    return InlineKeyboardMarkup(buttons)


def success_keyboard():
    buttons = [
        [InlineKeyboardButton("🚀 Перейти в канал", url=TARGET_CHANNEL_URL)]
    ]

    return InlineKeyboardMarkup(buttons)


# =========================================
# ПРОВЕРКА ПОДПИСКИ
# =========================================
async def is_subscribed(user_id: int, context: ContextTypes.DEFAULT_TYPE):
    chat_id, _, _ = REQUIRED_CHANNEL

    try:
        member = await context.bot.get_chat_member(chat_id, user_id)

        return member.status not in ["left", "kicked"]

    except Forbidden:
        return False


# =========================================
# /start
# =========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    subscribed = await is_subscribed(user_id, context)

    if not subscribed:
        await update.message.reply_text(
            "🤖 Чтобы подтвердить, что вы не бот,\n"
            "подпишитесь на канал ниже 👇",
            reply_markup=subscribe_keyboard(),
        )
        return

    await update.message.reply_text(
        "✅ Вы уже прошли проверку!",
        reply_markup=success_keyboard(),
    )


# =========================================
# CALLBACK КНОПКИ ПРОВЕРКИ
# =========================================
async def check_sub_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    await query.answer()

    subscribed = await is_subscribed(user_id, context)

    if not subscribed:
        try:
            await query.edit_message_text(
                "❌ Вы ещё не подписались на канал.\n\n"
                "Подпишитесь и нажмите проверить ещё раз 👇",
                reply_markup=subscribe_keyboard(),
            )

        except BadRequest as e:
            if "Message is not modified" in str(e):
                await query.answer(
                    "Вы всё ещё не подписаны 😉",
                    show_alert=True
                )
            else:
                raise

        return

    await query.edit_message_text(
        "✅ Вы успешно прошли проверку на бота!",
        reply_markup=success_keyboard(),
    )


# =========================================
# ЗАПУСК БОТА
# =========================================
def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN не найден в .env")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        CallbackQueryHandler(
            check_sub_callback,
            pattern="check_sub"
        )
    )

    print("Бот запущен 🚀")

    app.run_polling()


if __name__ == "__main__":
    main()