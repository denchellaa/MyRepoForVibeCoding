from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# Список вопросов для викторины
questions = [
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
            "image_url": None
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