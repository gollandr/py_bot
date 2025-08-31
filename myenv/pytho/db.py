import aiosqlite
import json

# Зададим имя базы данных
DB_NAME = 'quiz_bot.db'
FILE_QUESTIONS = 'questions.txt'

# Структура квиза
quiz_data = [
    {
        'question': 'Что такое Python?',
        'options': ['Язык программирования', 'Тип данных', 'Музыкальный инструмент', 'Змея на английском'],
        'correct_option': 0
    },
    {
        'question': 'Какой тип данных используется для хранения целых чисел?',
        'options': ['int', 'float', 'str', 'natural'],
        'correct_option': 0
    },
    {
        'question': 'Какой тип данных используется для хранения чисел с плавающей точкой?',
        'options': ['int', 'float', 'str', 'natural'],
        'correct_option': 1
    },
    {
        'question': 'Что выведет следующий код?\nx = 5\ny = 10\nprint(x + y * 2)',
        'options': ['20', '25', '30', 'Ошибка'],
        'correct_option': 1
    },
    {
        'question': 'Какой тип данных возвращает функция input() в Python?',
        'options': ['int', 'float', 'str', 'bool'],
        'correct_option': 2
    },
    {
        'question': 'Какой оператор используется для возведения числа в степень в Python?',
        'options': ['^', '*', '**', '//'],
        'correct_option': 2
    },
    {
        'question': 'Как создать список в Python?',
        'options': ['list = {1, 2, 3}', 'list = [1, 2, 3]', 'list = (1, 2, 3)', 'list = <1, 2, 3>'],
        'correct_option': 1
    },
    {
        'question': 'Какой метод списка добавляет элемент в его конец?',
        'options': ['insert()', 'append()', 'add()', 'push()'],
        'correct_option': 1
    },
    {
        'question': 'Какой метод используется для преобразования строки в целое число?',
        'options': ['int()', 'float()', 'str()', 'chr()'],
        'correct_option': 0
    },
    {
        'question': 'Что такое None в Python?',
        'options': ['Специальный тип данных, который обозначает пустое значение', 
                    'Пустой список', 
                    'Неопределенная переменная', 
                    'Логическое значение'],
        'correct_option': 0
    },
]

stat = dict()

async def add_user_to_stat(user_id: int):
    stat[user_id] = 0

async def update_user_stat(user_id: int):
    stat[user_id] = stat[user_id] + 1

async def get_stat():
    return stat

async def count_question():
    with open(FILE_QUESTIONS, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    return len(questions)


async def get_question(user_id: int):
    current_question_index = await get_quiz_index(user_id)
    with open(FILE_QUESTIONS, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    return questions[current_question_index]

async def get_question_by_id(question_id: int):
    with open(FILE_QUESTIONS, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    return questions[question_id]
    

async def write_questions():
    with open(FILE_QUESTIONS, 'w', encoding='utf-8') as f:
        json.dump(quiz_data, f, ensure_ascii=False, indent=4)


async def create_table():
    # Создаем соединение с базой данных (если она не существует, она будет создана)

    async with aiosqlite.connect(DB_NAME) as db:
        # Создаем таблицу
        await db.execute('''CREATE TABLE IF NOT EXISTS quiz_state (user_id INTEGER PRIMARY KEY, question_index INTEGER)''')
        # Сохраняем изменения
        await db.commit()


async def update_quiz_index(user_id, index):
    # Создаем соединение с базой данных (если она не существует, она будет создана)
    async with aiosqlite.connect(DB_NAME) as db:
        # Вставляем новую запись или заменяем ее, если с данным user_id уже существует
        await db.execute('INSERT OR REPLACE INTO quiz_state (user_id, question_index) VALUES (?, ?)', (user_id, index))
        # Сохраняем изменения
        await db.commit()


async def get_quiz_index(user_id):
     # Подключаемся к базе данных
     async with aiosqlite.connect(DB_NAME) as db:
        # Получаем запись для заданного пользователя
        async with db.execute('SELECT question_index FROM quiz_state WHERE user_id = (?)', (user_id, )) as cursor:
            # Возвращаем результат
            results = await cursor.fetchone()
            if results is not None:
                return results[0]
            else:
                return 0