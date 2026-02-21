document.addEventListener('DOMContentLoaded', () => {
    // Получаем ссылки на элементы DOM
    const quizContainer = document.getElementById('quiz-container');
    const submitButton = document.getElementById('submit-button');
    const resultsContainer = document.getElementById('results-container');
    const scoreDisplay = document.getElementById('score-display');
    const detailedResults = document.getElementById('detailed-results');
    const restartButton = document.getElementById('restart-button');

    let questionsData = []; // Для хранения загруженных вопросов

    // Функция для загрузки вопросов с сервера
    async function loadQuestions() {
        quizContainer.innerHTML = '<p>Загрузка вопросов...</p>';
        submitButton.style.display = 'none'; // Скрываем кнопку в начале загрузки
        resultsContainer.style.display = 'none';

        try {
            const response = await fetch('/get_questions');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            questionsData = await response.json();

            if (questionsData && questionsData.length > 0) {
                displayQuestions(); // Вызов displayQuestions
                submitButton.style.display = 'block'; // Показываем кнопку только если есть вопросы
            } else {
                quizContainer.innerHTML = '<p>Вопросов для викторины пока нет. Пожалуйста, попробуйте позже.</p>';
                submitButton.style.display = 'none'; // Убедимся, что кнопка скрыта, если нет вопросов
            }

        } catch (error) {
            quizContainer.innerHTML = `<p style="color: red;">Ошибка при загрузке вопросов: ${error.message}</p>`;
            console.error('Ошибка при загрузке вопросов:', error);
            submitButton.style.display = 'none'; // Также скрываем кнопку при ошибке загрузки
        }
    }

    // <-- !!! ВАЖНО: displayQuestions должна быть определена ЗДЕСЬ, внутри этого же DOMContentLoaded !!! -->
    // Функция для отображения вопросов на странице
    function displayQuestions() {
        quizContainer.innerHTML = ''; // Очищаем контейнер перед добавлением новых вопросов
        questionsData.forEach((q, index) => {
            const questionBlock = document.createElement('div');
            questionBlock.classList.add('question-block');

            questionBlock.innerHTML = `
                <p>Вопрос ${index + 1}: ${q.question}</p>
                <ul class="options-list">
                    ${q.options.map(option => `
                        <li>
                            <label>
                                <input type="radio" name="question${index}" value="${option}">
                                ${option}
                            </label>
                        </li>
                    `).join('')}
                </ul>
            `;
            quizContainer.appendChild(questionBlock);
        });
    }

    // <-- !!! И getUserAnswers тоже должна быть здесь !!! -->
    // Функция для сбора ответов пользователя
    function getUserAnswers() {
        const answers = [];
        questionsData.forEach((_, index) => {
            const selectedOption = document.querySelector(`input[name="question${index}"]:checked`);
            answers.push(selectedOption ? selectedOption.value : null); // null, если ответ не выбран
        });
        return answers;
    }

    // <-- !!! И submitButton.addEventListener тоже должна быть здесь !!! -->
    // Обработчик события клика по кнопке "Завершить викторину"
    submitButton.addEventListener('click', async () => {
        const userAnswers = getUserAnswers();

        if (userAnswers.some(answer => answer === null)) {
            alert('Пожалуйста, ответьте на все вопросы, прежде чем завершить викторину!');
            return;
        }

        try {
            const response = await fetch('/submit_answers', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ answers: userAnswers })
            });

            if (!response.ok) {
                // Если сервер возвращает ошибку, можно попытаться прочитать её из JSON
                const errorData = await response.json().catch(() => ({ message: `HTTP error! Status: ${response.status}` }));
                throw new Error(errorData.message || `HTTP error! Status: ${response.status}`);
            }

            const result = await response.json();
            showResults(result); // Вызов showResults
        } catch (error) {
            alert(`Ошибка при отправке ответов: ${error.message}`);
            console.error('Ошибка при отправке ответов:', error);
        }
    });


    // <-- !!! И showResults тоже должна быть здесь !!! -->
    // Функция для отображения результатов
    function showResults(result) {
        quizContainer.style.display = 'none';
        submitButton.style.display = 'none';
        resultsContainer.style.display = 'block';

        scoreDisplay.textContent = `Ваш счет: ${result.score} из ${result.total_questions}`;
        detailedResults.innerHTML = ''; // Очищаем предыдущие результаты

        result.results.forEach((item, index) => {
            const resultItem = document.createElement('div');
            resultItem.classList.add('result-item');
            resultItem.innerHTML = `
                <p class="question">Вопрос ${index + 1}: ${item.question}</p>
                <p>Ваш ответ: <span class="user-answer ${item.is_correct ? 'correct' : 'incorrect'}">
                    ${item.user_answer || "Нет ответа"}
                </span></p>
                ${!item.is_correct ? `<p class="correct-answer-text">Правильный ответ: ${item.correct_answer}</p>` : ''}
            `;
            detailedResults.appendChild(resultItem);
        });
    }

    // <-- !!! И restartButton.addEventListener тоже должна быть здесь !!! -->
    // Обработчик кнопки "Начать заново"
    restartButton.addEventListener('click', () => {
        resultsContainer.style.display = 'none';
        quizContainer.style.display = 'block';
        loadQuestions(); // Перезагружаем вопросы
    });

    // Инициализация загрузки вопросов при первой загрузке страницы
    loadQuestions();
}); // КОНЕЦ document.addEventListener('DOMContentLoaded', ...)