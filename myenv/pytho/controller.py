import asyncio
import logging
import db
from aiogram import Bot, Dispatcher, types
from aiogram.filters.command import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram import F

# Включаем логирование, чтобы не пропустить важные сообщения
logging.basicConfig(level=logging.INFO)

# Замените "YOUR_BOT_TOKEN" на токен, который вы получили от BotFather
API_TOKEN = "TOKEN"

# Объект бота
bot = Bot(token=API_TOKEN)
# Диспетчер
dp = Dispatcher()


def generate_options_keyboard(answer_options, right_answer):
    builder = InlineKeyboardBuilder()

    for option in answer_options:
        builder.add(
            types.InlineKeyboardButton(
                text=option,
                callback_data=(
                    "right_answer" if option == right_answer else "wrong_answer"
                ),
            )
        )

    builder.adjust(1)
    return builder.as_markup()


@dp.callback_query(F.data == "right_answer")
async def right_answer(callback: types.CallbackQuery):

    await db.update_user_stat(callback.from_user.id)

    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None,
    )

    current_question_index = await db.get_quiz_index(callback.from_user.id)
    question = await db.get_question_by_id(current_question_index)

    await callback.message.answer(
        f"Верно! Правильный ответ: {question['options'][question['correct_option']]}"
    )
    current_question_index = await db.get_quiz_index(callback.from_user.id)
    # Обновление номера текущего вопроса в базе данных
    current_question_index += 1
    await db.update_quiz_index(callback.from_user.id, current_question_index)
    count_question = await db.count_question()

    if current_question_index < count_question:
        await print_question(callback.message, callback.from_user.id)
    else:
        stat = await db.get_stat()
        await callback.message.answer(
            f"Это был последний вопрос. Квиз завершен!\nВы ответили правильно на {round(stat[callback.from_user.id] / count_question * 100)}% вопросов"
        )


@dp.callback_query(F.data == "wrong_answer")
async def wrong_answer(callback: types.CallbackQuery):
    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None,
    )

    # Получение текущего вопроса из словаря состояний пользователя
    current_question_index = await db.get_quiz_index(callback.from_user.id)
    question = await db.get_question_by_id(current_question_index)

    await callback.message.answer(
        f"Неправильно. Правильный ответ: {question['options'][question['correct_option']]}"
    )

    # Обновление номера текущего вопроса в базе данных
    current_question_index += 1
    await db.update_quiz_index(callback.from_user.id, current_question_index)
    count_question = await db.count_question()

    if current_question_index < count_question:
        await print_question(callback.message, callback.from_user.id)
    else:
        stat = await db.get_stat()
        await callback.message.answer(
            f"Это был последний вопрос. Квиз завершен!\nВы ответили правильно на {round(stat[callback.from_user.id] / count_question * 100)}% вопросов"
        )


async def print_question(message, user_id):
    question = await db.get_question(user_id)
    correct_index = question["correct_option"]
    opts = question["options"]
    kb = generate_options_keyboard(opts, opts[correct_index])
    await message.answer(f"{question['question']}", reply_markup=kb)


async def new_quiz(message):
    user_id = message.from_user.id
    current_question_index = 0
    await db.update_quiz_index(user_id, current_question_index)
    await print_question(message, user_id)


# Хэндлер на команду /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    builder = ReplyKeyboardBuilder()
    builder.add(types.KeyboardButton(text="Начать игру"), types.KeyboardButton(text="Показать статистику"))
    await message.answer(
        "Добро пожаловать в квиз!", reply_markup=builder.as_markup(resize_keyboard=True)
    )


# Хэндлер на команду /quiz
@dp.message(F.text == "Начать игру")
@dp.message(Command("quiz"))
async def cmd_quiz(message: types.Message):

    await message.answer(f"Давайте начнем квиз!")
    await db.add_user_to_stat(message.from_user.id)
    await new_quiz(message)


@dp.message(F.text == "Показать статистику")
@dp.message(Command("stat"))
async def cmd_quiz(message: types.Message):
    stat = await db.get_stat()
    count_users = len(stat)
    if count_users == 0:
        await message.answer("Пока никто не проходил тест")
    else:
        count_right_answers = sum(stat.values())
        count_questions = await db.count_question()
        await message.answer(f"Процент правильных ответов составил {round(count_right_answers / (count_users * count_questions) * 100)}%")


# Запуск процесса поллинга новых апдейтов
async def main():

    # Запускаем создание таблицы базы данных
    await db.create_table()
    await db.write_questions()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
