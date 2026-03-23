import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery

import db
import gpt
from config import BOT_TOKEN, ALLOWED_USER_IDS
from keyboards import confirm_expense_kb, history_kb

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def is_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True
    return user_id in ALLOWED_USER_IDS


@dp.message(CommandStart())
async def cmd_start(msg: Message):
    if not is_allowed(msg.from_user.id):
        return

    await msg.answer(
        "Hey! Just send me a message about what you spent and I'll log it.\n\n"
        "Examples:\n"
        "• <i>spent 12.50 on coffee</i>\n"
        "• <i>groceries 85</i>\n"
        "• <i>uber 22 to the airport</i>\n\n"
        "Commands:\n"
        "/stats - monthly breakdown\n"
        "/history - last 10 expenses",
        parse_mode="HTML"
    )


@dp.message(Command("stats"))
async def cmd_stats(msg: Message):
    if not is_allowed(msg.from_user.id):
        return

    now = datetime.now()
    rows = await db.get_monthly_stats(msg.from_user.id, now.year, now.month)
    total = await db.get_monthly_total(msg.from_user.id, now.year, now.month)

    if not rows:
        await msg.answer("No expenses logged this month yet.")
        return

    month_name = now.strftime("%B %Y")
    lines = [f"<b>{month_name}</b>\n"]

    for r in rows:
        lines.append(f"  {r['category']}: {r['total']:.2f}  ({r['count']} entries)")

    lines.append(f"\n<b>Total: {total:.2f}</b>")

    await msg.answer("\n".join(lines), parse_mode="HTML")


@dp.message(Command("history"))
async def cmd_history(msg: Message):
    if not is_allowed(msg.from_user.id):
        return

    expenses = await db.get_history(msg.from_user.id, limit=10)

    if not expenses:
        await msg.answer("No expenses yet. Try logging one!")
        return

    lines = ["<b>Last 10 expenses:</b>\n"]
    for e in expenses:
        date = e["created_at"][:10]
        desc = e["description"] or e["category"]
        lines.append(f"#{e['id']}  {date}  {e['category']}  <b>{e['amount']:.2f}</b>  — {desc}")

    # TODO: add pagination if history gets long

    await msg.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=history_kb(expenses)
    )


@dp.message(F.text)
async def handle_expense_text(msg: Message):
    if not is_allowed(msg.from_user.id):
        return

    text = msg.text.strip()

    # skip very short messages, probably not an expense
    if len(text) < 3:
        return

    # let the user know we're thinking
    thinking = await msg.answer("...")

    parsed = await gpt.parse_expense(text)

    if not parsed:
        await thinking.edit_text(
            "Couldn't figure out the expense from that. Try something like: <i>spent 50 on lunch</i>",
            parse_mode="HTML"
        )
        return

    expense_id = await db.add_expense(
        user_id=msg.from_user.id,
        amount=parsed["amount"],
        category=parsed["category"],
        description=parsed["description"]
    )

    reply = (
        f"Logged!\n"
        f"<b>{parsed['amount']:.2f}</b> — {parsed['category']}\n"
        f"<i>{parsed['description']}</i>"
    )

    await thinking.edit_text(
        reply,
        parse_mode="HTML",
        reply_markup=confirm_expense_kb(expense_id)
    )


@dp.callback_query(F.data.startswith("del:"))
async def cb_delete(cb: CallbackQuery):
    expense_id = int(cb.data.split(":")[1])

    deleted = await db.delete_expense(expense_id, cb.from_user.id)

    if deleted:
        await cb.answer("Deleted.")
        await cb.message.edit_text(
            cb.message.text + "\n\n<i>(deleted)</i>",
            parse_mode="HTML",
            reply_markup=None
        )
    else:
        await cb.answer("Couldn't delete that - maybe it's already gone?", show_alert=True)


@dp.callback_query(F.data == "noop")
async def cb_noop(cb: CallbackQuery):
    await cb.answer()


async def main():
    await db.init()
    logger.info("Starting bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
