import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from db.database import save_idea, get_all_ideas

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет.\n\n"
        "Я сохраняю твои идеи — молча и без оценок.\n\n"
        "Как пользоваться:\n"
        "• Просто пиши любую мысль или идею — я сохраню её с датой\n"
        "• /history — последние 10 идей\n\n"
        "Каждое утро в назначенное время я пришлю анализ: "
        "паттерны, эволюцию мышления и вопрос дня."
    )


@router.message(Command("history"))
async def cmd_history(message: Message) -> None:
    user_id = message.from_user.id
    try:
        all_ideas = await get_all_ideas(user_id)
    except Exception:
        logger.exception("Failed to fetch history for user %s", user_id)
        await message.answer("Не удалось загрузить историю. Попробуй позже.")
        return

    if not all_ideas:
        await message.answer("Идей пока нет. Напиши что-нибудь — я сохраню.")
        return

    last10 = all_ideas[-10:]
    lines = [f"[{idea['date']}] {idea['text']}" for idea in last10]
    await message.answer("\n".join(lines))


@router.message(F.text)
async def handle_idea(message: Message) -> None:
    user_id = message.from_user.id
    text = message.text.strip()

    if not text:
        return

    try:
        await save_idea(user_id, text)
    except Exception:
        logger.exception("Failed to save idea for user %s", user_id)
        await message.answer("Не удалось сохранить. Попробуй ещё раз.")
        return

    await message.answer("✓ сохранено")
