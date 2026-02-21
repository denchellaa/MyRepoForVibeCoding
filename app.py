from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# Список вопросов для викторины
questions = [
    {
        "question": "Какая планета Солнечной системы известна как «Красная планета»?",
        "options": ["Венера", "Марс", "Юпитер", "Сатурн"],
        "answer": "Марс",
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/0/02/OSIRIS_Mars_true_color.jpg" # Пример URL изображения
    },
    {
        "question": "Какая галактика является нашей родной галактикой?",
        "options": ["Андромеда", "Треугольник", "Млечный Путь", "Сомбреро"],
        "answer": "Млечный Путь",
        "image_url": None
    },
    {
        "question": "Как называется крупнейший спутник Юпитера?",
        "options": ["Европа", "Ио", "Ганимед", "Каллисто"],
        "answer": "Ганимед",
        "image_url": None
    },
    {
        "question": "Какой астронавт первым ступил на Луну?",
        "options": ["Юрий Гагарин", "Нил Армстронг", "Базз Олдрин", "Алексей Леонов"],
        "answer": "Нил Армстронг",
        "image_url": None
    },
    {
        "question": "Что находится в центре большинства больших галактик?",
        "options": ["Гигантская звезда", "Масса темной материи", "Сверхмассивная черная дыра", "Пустота"],
        "answer": "Сверхмассивная черная дыра",
        "image_url": None
    },
    {
        "question": "Какая из этих планет является газовым гигантом?",
        "options": ["Земля", "Марс", "Венера", "Нептун"],
        "answer": "Нептун",
        "image_url": None
    },
    {
        "question": "Какой космический телескоп произвел самые известные и захватывающие изображения ранней Вселенной?",
        "options": ["Телескоп Хаббла", "Телескоп Спитцера", "Телескоп Джеймса Уэбба", "Телескоп Кеплер"],
        "answer": "Телескоп Джеймса Уэбба",
        "image_url": None
    },
    {
        "question": "Примерно сколько времени занимает свету от Солнца, чтобы достичь Земли?",
        "options": ["8 секунд", "8 минут", "8 часов", "8 дней"],
        "answer": "8 минут",
        "image_url": None
    },
    {
        "question": "Какое явление происходит, когда звезда исчерпывает свое топливо и коллапсирует под действием собственной гравитации?",
        "options": ["Новая", "Сверхновая", "Белый карлик", "Квазар"],
        "answer": "Сверхновая",
        "image_url": None
    },
    {
        "question": "Какую планету называют «утренней звездой» или «вечерней звездой» из-за ее яркого сияния?",
        "options": ["Меркурий", "Венера", "Юпитер", "Сатурн"],
        "answer": "Венера",
        "image_url": None
    }
]

@app.route('/')
def index():
    """Отображает главную страницу викторины."""
    return render_template('index.html')

@app.route('/get_questions')
def get_questions():
    """Возвращает список вопросов в формате JSON (без изображений)."""
    questions_for_client = []
    # Если questions глобально пуст, этот список тоже будет пуст
    for q in questions:
        questions_for_client.append({
            "question": q["question"],
            "options": q["options"],
            "image_url": q.get("image_url") # Возвращаем image_url, если он есть
        })
    return jsonify(questions_for_client)

@app.route('/submit_answers', methods=['POST'])
def submit_answers():
    """
    Принимает ответы от пользователя, проверяет их и возвращает результат.
    """
    user_answers = request.json.get('answers')

    # *** ДОБАВЛЕНИЯ ЗДЕСЬ ***
    if not questions: # Если на сервере нет вопросов
        return jsonify({"error": "На сервере нет вопросов для викторины."}, 400)
    # *** КОНЕЦ ДОБАВЛЕНИЙ ***

    score = 0
    results = []

    # Убедимся, что user_answers является списком.
    # Если клиент отправил что-то другое, это может вызвать ошибку.
    if not isinstance(user_answers, list):
        return jsonify({"error": "Неверный формат данных ответов. Ожидался список."}, 400)

    for i, user_answer_text in enumerate(user_answers):
        # Проверяем, что индекс не выходит за пределы списка вопросов на сервере
        if i < len(questions):
            correct_answer = questions[i]["answer"]
            is_correct = (user_answer_text == correct_answer)
            if is_correct:
                score += 1

            results.append({
                "question": questions[i]["question"],
                "user_answer": user_answer_text,
                "correct_answer": correct_answer,
                "is_correct": is_correct
            })
        else:
            # Обработка случая, когда клиент отправил больше ответов, чем вопросов на сервере
            # Это может произойти, если вопросы изменились, пока пользователь отвечал
            results.append({
                "question": f"Неизвестный вопрос (индекс {i})",
                "user_answer": user_answer_text,
                "correct_answer": "N/A",
                "is_correct": False,
                "note": "Этот ответ был для вопроса, которого нет на сервере."
            })


    total_questions = len(questions)
    return jsonify({
        "score": score,
        "total_questions": total_questions,
        "results": results
    })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=False, host='0.0.0.0', port=port)