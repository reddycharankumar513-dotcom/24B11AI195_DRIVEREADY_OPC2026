"""Telegram entry point for the BEKERY order assistant."""
import asyncio
import logging
import os
import uuid

from dotenv import load_dotenv
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    handlers=[logging.FileHandler("team.log", encoding="utf-8"), logging.StreamHandler()],
)
logging.getLogger("httpx").setLevel(logging.WARNING)

from core import BUSINESS_NAME, MENU
from team import graph

log = logging.getLogger("team")
OWNER_CHAT_ID = int(os.environ["OWNER_CHAT_ID"])
pending = {}


def run_team(payload, thread_id):
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    return graph.invoke(payload, config)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        f"Hi! I'm the {BUSINESS_NAME} helper. Ask about the menu or place an order."
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = [f"{item.title()}: Rs {amount}" for item, amount in MENU.items()]
    await update.message.reply_text(f"{BUSINESS_NAME} menu\n" + "\n".join(lines))


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Your chat id is {update.effective_chat.id}")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    text = update.message.text.strip()
    if chat_id == OWNER_CHAT_ID:
        text = "Owner: " + text
    thread_id = str(uuid.uuid4())
    log.info("telegram: new request from %s", "owner" if chat_id == OWNER_CHAT_ID else "customer")
    try:
        result = await asyncio.to_thread(run_team, {"message": text, "done": []}, thread_id)
    except GraphRecursionError:
        await update.message.reply_text(
            "Sorry, that took longer than expected. The owner will reply personally."
        )
        return
    except Exception:
        log.exception("team error")
        await update.message.reply_text("Sorry, something went wrong. Please try again in a minute.")
        return

    if "__interrupt__" in result:
        order = result["__interrupt__"][0].value["order"]
        pending[thread_id] = chat_id
        buttons = InlineKeyboardMarkup([[
            InlineKeyboardButton("Approve", callback_data=f"yes|{thread_id}"),
            InlineKeyboardButton("Decline", callback_data=f"no|{thread_id}"),
        ]])
        await context.bot.send_message(
            OWNER_CHAT_ID,
            f"New order: {order['name']} · {order['email']} · {order['qty']} x {order['item']}"
            f"{' (eggless)' if order['eggless'] else ''} · {order['date']} · Rs {order['total']}",
            reply_markup=buttons,
        )
    await update.message.reply_text(result.get("reply", "Thanks! We'll get back to you."))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.from_user.id != OWNER_CHAT_ID:
        await query.answer("Only the owner can approve orders.", show_alert=True)
        return
    try:
        answer, thread_id = query.data.split("|", 1)
    except (AttributeError, ValueError):
        await query.edit_message_text("Invalid approval request.")
        return
    if answer not in ("yes", "no"):
        await query.edit_message_text("Invalid approval request.")
        return
    customer = pending.pop(thread_id, None)
    if customer is None:
        await query.edit_message_text("Already handled or expired.")
        return
    try:
        result = await asyncio.to_thread(run_team, Command(resume=answer), thread_id)
    except Exception:
        log.exception("approval processing failed")
        pending[thread_id] = customer
        await query.edit_message_text("Could not process this decision. Please retry or contact support.")
        return
    status = "Approved" if answer == "yes" else "Declined"
    await query.edit_message_text(query.message.text + f"\n{status}")
    await context.bot.send_message(customer, result["reply"])


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in .env")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
