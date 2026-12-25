<div align="center">
  <img src="assets/cover.svg" alt="Karkas Telegram Shop Bot" width="100%" />
</div>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/aiogram-3.x-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="aiogram 3" />
  <img src="https://img.shields.io/badge/SQLite-persistent-FF7A2F?style=for-the-badge" alt="SQLite" />
</p>

## Модульный Telegram-магазин и воронка заявок

Production-шаблон бота на **aiogram 3 + SQLite**: каталог услуг, inline-корзина, оформление заказа, FSM-форма брифа, уведомления администратору и `/orders`.

```mermaid
flowchart LR
  User["Пользователь"] --> Menu["Главное меню"]
  Menu --> Cat["Каталог (inline)"]
  Cat --> Cart["Корзина (SQLite)"]
  Cart --> Checkout["Оформление заказа"]
  Menu --> Lead["FSM Заявка"]
  Checkout --> Admin["Уведомление админу"]
  Lead --> Admin
```

### Структура
```text
├── bot.py              # Роутеры, FSM и запуск polling
├── src/db.py           # SQLite-слой (products, cart, orders, leads)
├── src/keyboards.py    # Inline и reply клавиатуры
├── tests/test_db.py    # Автотесты бизнес-логики
└── Dockerfile          # Запуск в контейнере
```

### Запуск
```bash
pip install -r requirements.txt
cp .env.example .env
python bot.py
```

---
<div align="center">
  <img src="assets/preview.webp" alt="Telegram Shop Bot visual" width="72%" />
  <br />
  <sub>Сделано в <a href="https://karkas-dev.github.io"><b>Karkas</b></a> · <a href="https://t.me/ne_dosyp">@ne_dosyp</a></sub>
</div>
