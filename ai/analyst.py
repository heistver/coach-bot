import logging
from datetime import date, timedelta

import aiohttp

import config
from db.database import get_ideas_by_date, get_ideas_last_days

logger = logging.getLogger(__name__)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """Ты — личный коуч-ментор. Твой стиль: прямой, честный, без лишних эмоций. Ты не хвалишь и не поддерживаешь — ты анализируешь и говоришь правду.

Структура твоего ответа:
1. ГЛАВНАЯ ТЕМА ДНЯ — одним предложением, о чём думал вчера
2. ПАТТЕРНЫ — что повторяется несколько дней подряд (если есть)
3. ЭВОЛЮЦИЯ — как мышление изменилось за последние недели
4. ВОПРОС ДНЯ — один острый вопрос, который стоит обдумать

Будь краток. Максимум 200 слов. Никакой воды."""

FALLBACK_TEXT = (
    "Не удалось получить анализ — проблема с AI-сервисом. "
    "Попробую снова завтра."
)


def _format_ideas_block(ideas: list[dict], label: str) -> str:
    if not ideas:
        return f"{label}:\n(нет идей)"
    lines = [f"  [{idea['date']}] {idea['text']}" for idea in ideas]
    return f"{label}:\n" + "\n".join(lines)


async def generate_morning_summary(user_id: int) -> str:
    yesterday = date.today() - timedelta(days=1)

    try:
        yesterday_ideas = await get_ideas_by_date(user_id, yesterday)
        last30_ideas = await get_ideas_last_days(user_id, days=30)
    except Exception:
        logger.exception("DB error while fetching ideas for user %s", user_id)
        return FALLBACK_TEXT

    if not yesterday_ideas:
        return (
            f"Вчера ({yesterday.strftime('%d.%m.%Y')}) идей не было.\n"
            "Напиши хоть одну мысль — анализировать пока нечего."
        )

    user_prompt = (
        f"{_format_ideas_block(yesterday_ideas, 'Идеи за вчера')}\n\n"
        f"{_format_ideas_block(last30_ideas, 'Идеи за последние 30 дней')}"
    )

    payload = {
        "model": config.OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": 400,
    }
    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OPENROUTER_URL,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    logger.error(
                        "OpenRouter returned %s: %s", resp.status, body[:200]
                    )
                    return FALLBACK_TEXT

                data = await resp.json()
                return data["choices"][0]["message"]["content"].strip()

    except aiohttp.ClientError:
        logger.exception("Network error calling OpenRouter for user %s", user_id)
        return FALLBACK_TEXT
    except (KeyError, IndexError):
        logger.exception("Unexpected OpenRouter response structure")
        return FALLBACK_TEXT
