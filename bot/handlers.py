import os
from aiogram import Bot, Dispatcher
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, InputFile
from aiogram.filters import CommandStart
from aiogram.exceptions import TelegramAPIError
from django.conf import settings
from apps.listening_app.models import Listening
from asgiref.sync import sync_to_async
from aiogram.types import FSInputFile

LEVEL_PREFIX = "level:"
LISTEN_PREFIX = "listen:"


def create_levels_kb() -> InlineKeyboardMarkup:
    """Клавиатура с уровнями 1–10"""
    buttons = [InlineKeyboardButton(text=str(i), callback_data=f"{LEVEL_PREFIX}{i}") for i in range(1, 11)]
    rows = [buttons[i:i+5] for i in range(0, len(buttons), 5)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def create_listenings_kb(listenings) -> InlineKeyboardMarkup:
    """Клавиатура с аудиоуроками и кнопкой назад"""
    rows = [[InlineKeyboardButton(text=lst.title, callback_data=f"{LISTEN_PREFIX}{lst.id}")] for lst in listenings]
    rows.append([InlineKeyboardButton(text="⬅️ Back to levels", callback_data="back_levels")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def register_handlers(dp: Dispatcher, bot: Bot):

    @dp.message(CommandStart())
    async def start(message: Message):
        text = "Choose your level (1–10):"
        kb = create_levels_kb()
        await message.answer(text, reply_markup=kb)

    @dp.callback_query(lambda c: c.data and c.data.startswith(LEVEL_PREFIX))
    async def level_cb(query: CallbackQuery):
        level = int(query.data.split(":", 1)[1])
        listenings = await sync_to_async(list)(Listening.objects.filter(level=level).order_by("created_at"))

        if not listenings:
            await query.message.answer(f"No listening for level {level}.")
            await query.answer()
            return

        kb = create_listenings_kb(listenings)
        await query.message.answer(f"Listenings for level {level}:", reply_markup=kb)
        await query.answer()

    @dp.callback_query(lambda c: c.data and c.data.startswith(LISTEN_PREFIX))
    async def listen_cb(query: CallbackQuery):
        item_id = int(query.data.split(":", 1)[1])
        try:
            lst = await sync_to_async(Listening.objects.get)(pk=item_id)
        except Listening.DoesNotExist:
            await query.answer("Not found", show_alert=True)
            return

        try:
            if lst.telegram_file_id:
                # Отправляем аудио по Telegram file_id
                await query.message.answer_audio(lst.telegram_file_id, caption=lst.title)
            elif lst.audio_file:
                # Берем путь к файлу через name
                file_path = os.path.join(settings.MEDIA_ROOT, lst.audio_file.name)
                if os.path.exists(file_path):
                    input_file = FSInputFile(file_path)
                    msg = await query.message.answer_audio(audio=input_file, caption=lst.title)
                    lst.telegram_file_id = msg.audio.file_id
                    await sync_to_async(lst.save)()
                else:
                    await query.message.answer("File not found on server.")
            else:
                await query.message.answer("Audio not set.")
        except TelegramAPIError as e:
            await query.message.answer("Error: " + str(e))

        await query.answer()

    @dp.callback_query(lambda c: c.data == "back_levels")
    async def back_levels_cb(query: CallbackQuery):
        kb = create_levels_kb()
        await query.message.answer("Choose your level (1–10):", reply_markup=kb)
        await query.answer()
