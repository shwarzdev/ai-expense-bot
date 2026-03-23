from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def confirm_expense_kb(expense_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Delete", callback_data=f"del:{expense_id}"),
        InlineKeyboardButton(text="Keep", callback_data="noop")
    )
    return builder.as_markup()


def delete_expense_kb(expense_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Delete this entry", callback_data=f"del:{expense_id}")
    return builder.as_markup()


def history_kb(expenses: list) -> InlineKeyboardMarkup:
    """Builds a keyboard with delete buttons for each expense in history."""
    builder = InlineKeyboardBuilder()
    for e in expenses:
        label = "✕  #{id} {desc} ({amount})".format(
            id=e["id"],
            desc=e["description"][:20] if e["description"] else e["category"],
            amount=e["amount"]
        )
        builder.button(text=label, callback_data=f"del:{e['id']}")
    builder.adjust(1)
    return builder.as_markup()
