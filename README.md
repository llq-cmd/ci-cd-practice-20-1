# Currency Converter & Credit Calculator (CI/CD Practice 20.1)

## 1. Что за проект?
Консольно-графическое приложение (Python/Tkinter) для расчёта кредита и конвертации валют по курсу ЦБ РФ. Сохраняет курсы валют в локальную SQLite-базу currency.db и поддерживает автоматическое обновление данных через API cbr-xml-daily.ru.

## 2. Какие технологии используем?
- Python 3.11+
- Tkinter (графический интерфейс)
- SQLite3 (локальное хранение курсов валют)
- requests (запросы к API ЦБ РФ)
- unittest / pytest (автотесты)
- black (линтер/форматтер кода)
- GitHub Actions (CI: проверка стиля и тестов при push/PR)

## 3. Как поднять (запустить проект)?
1. Клонировать репозиторий:
   git clone https://github.com/<твой-логин>/<имя-репозитория>.git
   cd <имя-репозитория>
2. Создать и активировать виртуальное окружение:
   python -m venv venv
   venv\Scripts\activate
3. Установить зависимости:
   pip install -r requirements.txt
4. Запустить приложение:
   python main.py
5. Запустить тесты:
   pytest -v
6. Проверить форматирование Black:
   black --check .
