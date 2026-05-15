from dotenv import load_dotenv
import os

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ChatJoinRequestHandler,
    ContextTypes,
)

from telegram.error import (
    Forbidden,
    BadRequest
)

# =========================================
# CONFIG
# =========================================
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

# КАНАЛ КУДА ПОДАЮТ ЗАЯВКУ
CHANNEL_ID = os.getenv("CHANNEL_ID")

# КАНАЛ ДЛЯ ПРОВЕРКИ ПОДПИСКИ
REQUIRED_CHANNEL_ID = os.getenv("REQUIRED_CHANNEL_ID")

# ССЫЛКА НА КАНАЛ
REQUIRED_CHANNEL_URL = "https://t.me/nikitakuvsh_developer"


# =========================================
# КЛАВИАТУРА ПРОВЕРКИ
# =========================================
def subscribe_keyboard():
    buttons = [
        [
            InlineKeyboardButton(
                "📌 Подписаться",
                url=REQUIRED_CHANNEL_URL
            )
        ],
        [
            InlineKeyboardButton(
                "✅ Проверить подписку",
                callback_data="check_sub"
            )
        ]
    ]

    return InlineKeyboardMarkup(buttons)


# =========================================
# ПРОВЕРКА ПОДПИСКИ
# =========================================
async def is_subscribed(
    user_id: int,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        member = await context.bot.get_chat_member(
            REQUIRED_CHANNEL_ID,
            user_id
        )

        return member.status not in [
            "left",
            "kicked"
        ]

    except Exception:
        return False


# =========================================
# /start
# =========================================
async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Для вступления в канал "
        "необходимо подтвердить "
        "подписку 👇",
        reply_markup=subscribe_keyboard()
    )


# =========================================
# JOIN REQUEST
# =========================================
async def join_request(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.chat_join_request.from_user

    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=(
                f"{user.first_name}, приветствую 👋\n\n"
                "Заявку увидел ⏳\n\n"
                "Добавление происходит "
                "не сразу — обычно "
                "в течение суток.\n\n"
                "Я веду канал "
                "в закрытом формате, "
                "поэтому не пускаю "
                "всех подряд.\n\n"
                "Подпишись на канал "
                "и подтверди подписку "
                "для прохождения "
                "модерации 👇"
            ),
            reply_markup=subscribe_keyboard()
        )

    except Forbidden:
        print(
            f"Пользователь {user.id} "
            f"не открыл бота"
        )


# =========================================
# ПРОВЕРКА ПОДПИСКИ CALLBACK
# =========================================
async def check_sub_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    user = query.from_user

    await query.answer()

    subscribed = await is_subscribed(
        user.id,
        context
    )

    if not subscribed:

        try:
            await query.edit_message_text(
                "❌ Вы ещё не подписались "
                "на канал.\n\n"
                "Подпишитесь и нажмите "
                "проверить ещё раз 👇",
                reply_markup=subscribe_keyboard()
            )

        except BadRequest as e:

            if "Message is not modified" in str(e):

                await query.answer(
                    "Вы ещё не подписались 😉",
                    show_alert=True
                )

            else:
                raise

        return

    try:
        try:
            member = await context.bot.get_chat_member(
                CHANNEL_ID,
                user.id
            )

            # если уже в канале
            if member.status not in ["left", "kicked"]:

                await query.edit_message_text(
                    "✅ Вы уже находитесь в канале 🚀"
                )

                return

        except Exception:
            pass


        # approve только если ещё не внутри
        await context.bot.approve_chat_join_request(
            chat_id=CHANNEL_ID,
            user_id=user.id
        )
        # СОЗДАЁМ ОДНОРАЗОВУЮ ССЫЛКУ
        invite_link = await context.bot.create_chat_invite_link(
            chat_id=CHANNEL_ID,
            member_limit=1
        )

        await query.edit_message_text(
            "✅ Подписка подтверждена!\n\n"
            "Заявка одобрена 🚀",
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "🚀 Войти в канал",
                            url=invite_link.invite_link
                        )
                    ]
                ]
            )
        )

    except Exception as e:

        await query.edit_message_text(
            f"❌ Ошибка:\n{e}"
        )


# =========================================
# MAIN
# =========================================
def main():

    if not TOKEN:
        raise ValueError(
            "BOT_TOKEN не найден"
        )

    app = Application.builder().token(TOKEN).build()

    # /start
    app.add_handler(
        CommandHandler(
            "start",
            start
        )
    )

    # JOIN REQUEST
    app.add_handler(
        ChatJoinRequestHandler(
            join_request
        )
    )

    # ПРОВЕРКА ПОДПИСКИ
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