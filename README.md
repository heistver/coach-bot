# coach-bot

Telegram-бот, который молча сохраняет твои идеи и каждое утро присылает AI-анализ: паттерны мышления, эволюцию и вопрос дня.

## Деплой на Railway

### 1. Переменные окружения

В Railway Dashboard → твой проект → **Variables** добавь:

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен бота от @BotFather |
| `OPENROUTER_API_KEY` | API-ключ с openrouter.ai |
| `OPENROUTER_MODEL` | Модель, например `anthropic/claude-3.5-sonnet` |
| `MY_CHAT_ID` | Твой Telegram chat ID (узнать через @userinfobot) |
| `TIMEZONE` | Часовой пояс, например `Europe/Moscow` |
| `MORNING_HOUR` | Час отправки сводки (0–23), по умолчанию `8` |

### 2. Подключение репозитория

1. Railway Dashboard → **New Project** → **Deploy from GitHub repo**
2. Выбери репозиторий `coach-bot`
3. Railway автоматически обнаружит `Procfile` и запустит `worker: python main.py`
4. Добавь переменные окружения (шаг выше) — Railway перезапустит сервис

### 3. Проверка что бот работает

- Напиши боту любое сообщение — он должен ответить `✓ сохранено`
- Напиши `/start` — бот пришлёт приветствие
- Напиши `/history` — список сохранённых идей

### 4. Логи в Railway Dashboard

Railway Dashboard → твой проект → вкладка **Deployments** → кликни на активный деплой → раздел **Logs**.

Что искать в логах при старте:
```
Database initialised
Scheduler started — morning summary at 08:00 Europe/Moscow
Bot starting...
```

Если видишь `ERROR` или `CRITICAL` — скопируй строку и проверь переменные окружения.
