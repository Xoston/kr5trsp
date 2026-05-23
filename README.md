## Установка
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

## Локальный запуск
uvicorn app.main:app --reload

## Docker
docker compose up --build

## Тесты
pytest -v