"""Legacy aiogram router placeholder.

The bot runs on `telebot` (pyTelegramBotAPI) and does not use aiogram routers.
This module exists only to preserve the old file layout and must remain safe
to import (no aiogram imports, no decorators).
"""

user_router = None

__all__ = ["user_router"]


@user_router.callback_query(F.data == "support:rules")
async def rules(call: CallbackQuery) -> None:
    await call.message.answer(
        "Правила:\n1) Не спамить.\n2) Скрин должен быть читаемым.\n3) Обман = блокировка.",
        reply_markup=back_inline_kb(),
    )
    await call.answer()


@user_router.callback_query(F.data.in_({"back", "tasks:back"}))
async def back(call: CallbackQuery) -> None:
    await call.message.answer("Главное меню:", reply_markup=main_menu_kb())
    await call.answer()
