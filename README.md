# Military Education Innovation MCP

Україномовний навчальний прототип для викладача професійної військової освіти оперативного рівня.
Приклад заняття розвиває вміння слухачів відрізняти факти від припущень у відкритих джерелах.
Використовуйте тільки відкриті кейси й синтетичні оцінки. Репозиторій публічний.

Проєкт адаптує [структуру CP4](https://github.com/Volodymyr-Ch-M/Marry-Cristmas-Project/blob/main/scripts/package_starters.py)
і поєднує підходи Research та Planner. Реалізація використовує FastMCP та ClientSession із mcp 1.29.0.
Вихідний CP4 використовує mcp 2.3.0 з іншим API. Створіть окреме середовище для цього проєкту.

## Запуск у VS Code

1. Встановіть [Python 3.12](https://www.python.org/downloads/), [Git](https://git-scm.com/), [VS Code](https://code.visualstudio.com/) та розширення Python від Microsoft. На Windows перевірте у PowerShell команду `py -3.12 --version`. На Ubuntu потрібен модуль venv для Python 3.12.
2. У VS Code натисніть Ctrl+Shift+P → Git: Clone. Вставте `https://github.com/Volodymyr-Ch-M/Military-Education-Innovation-MCP.git`. Виберіть каталог і натисніть Open. Або розпакуйте ZIP з GitHub і відкрийте папку з prepare.py через File → Open Folder.
3. Перегляньте код і підтвердьте довіру до папки, якщо погоджуєтесь запускати його. Виберіть Terminal → Run Task… → **1 Prepare project**. Потрібен інтернет для встановлення залежностей. Скрипт створить .venv, встановить пакети та запустить перевірку.
4. Очікуйте `PASS: 3 MCP tools, 6 validation checks`. Через Ctrl+Shift+P → Python: Select Interpreter виберіть Python із .venv для редактора.
5. Для повторної демонстрації виберіть Terminal → Run Task… → **2 Run MCP demo**. Цей режим працює без моделі. Клієнт сам запускає server.py через stdio, отримує перелік інструментів і викликає їх. Окреме вікно сервера не потрібне.
6. Для природної мови встановіть [Ollama](https://ollama.com/download), запустіть застосунок і у новому терміналі виконайте `ollama pull llama3.2:3b`, потім `ollama list`. Якщо сервіс не запущений, виконайте `ollama serve` в окремому терміналі.
7. Виберіть **3 Ask my agent** та введіть один запит. Повторюйте завдання для кожного нового запиту. Перевірте назву й аргументи у рядку tools/call. Модель може помилитися або не вибрати інструмент. Агент показує результат сервера без переказу моделлю. Запит передається локальній Ollama на 127.0.0.1:11434.

### Запити для демонстрації

- Виклич recommend_teaching_method для 16 слухачів, 90 хвилин, мета analysis, рівень advanced, технології ["board"].
- Виклич design_learning_session. Тема «Критична оцінка відкритих джерел», мета analysis, 16 слухачів, 90 хвилин, рівень advanced, технології ["board"]. Обери метод автоматично.
- Виклич evaluate_learning_effectiveness з control_pre=[60,64], control_post=[72,76], experimental_pre=[60,62], experimental_post=[85,87].

### Запасний запуск з кореня проєкту

Windows PowerShell

```powershell
py -3.12 prepare.py
.\.venv\Scripts\python.exe probe.py
.\.venv\Scripts\python.exe agent.py
```

Ubuntu

```bash
python3.12 prepare.py
.venv/bin/python probe.py
.venv/bin/python agent.py
```

Якщо меню завдань порожнє, перевірте, що у відкритій папці є .vscode/tasks.json.
Якщо py не знайдено, перевірте встановлення Python Launcher та перезапустіть VS Code.
Якщо сервер чекає після ручного запуску, завершіть його Ctrl+C і запустіть probe.py.

## Як інтерпретувати результат

| Інструмент | Вхід | Очікування для [прикладів](expected.json) |
|---|---|---|
| recommend_teaching_method | goal, learners, minutes, level, technologies | Case Study, 80 балів |
| design_learning_session | ті ж поля, topic та необов'язковий method | 9 + 54 + 18 + 9 = 90 хвилин |
| evaluate_learning_effectiveness | чотири списки парних оцінок | контроль +12, експеримент +25, різниця +13 балів |

Мета goal набуває значень analysis, argumentation або reflection. Рівень level — basic або advanced (типове значення). Технології technologies — список із lms, board, video або порожній список. Межі — 1–200 слухачів, 20–240 хвилин.

У [functions.py](functions.py) задано авторську навчальну шкалу. Збіг мети дає 50 балів, рівня 20, рекомендованої чисельності 15 і технології 15. Це евристика для обговорення з викладачем, а не валідована оцінка ефективності. Мінімальна тривалість заняття для Case Study становить 30 хв, Debate 45 хв, AAR і Socratic dialogue 20 хв. За рівності балів діє порядок у METHODS. Перевіряйте відповідність меті, особливо за браку часу. Назву доступного методу можна передати вручну.

Для кожної групи збережіть однаковий порядок слухачів до і після заняття. Використовуйте спільну шкалу 0–100 і єдину рубрику. Приріст дорівнює середній зміні індивідуальних балів. Різниця дорівнює приросту експериментальної групи мінус приріст контрольної до округлення. Це описова статистика. За нею не можна встановити причинний вплив методу.

## Самостійна вправа CP4

Змініть у запиті мету на argumentation і технологію на video. Спрогнозуйте переможця для 90 хвилин, потім для 30 хвилин. Поясніть, чому змінюється вибір. Для перевірки без моделі виконайте у терміналі Python із .venv

```python
from functions import recommend_teaching_method
for minutes in (90, 30):
    print(recommend_teaching_method("argumentation", 16, minutes, "advanced", ["video"])[0])
```

Логіка міститься у functions.py, контракти у schemas.py, реєстрація у server.py. Файл probe.py перевіряє результати для фіксованих даних expected.json. Якщо змінюєте ці дані, оновіть і прогноз у тестах.
