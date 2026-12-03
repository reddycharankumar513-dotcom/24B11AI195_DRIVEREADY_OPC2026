"""LLM, FAQ, Google Sheets, CSV fallback, and Gmail integrations."""
import logging
import os
import smtplib
from email.message import EmailMessage
from functools import lru_cache

from dotenv import load_dotenv
from langchain.tools import tool

from core import MENU, ORDER_FIELDS, price, save_order_csv

load_dotenv()
log = logging.getLogger("team")


@lru_cache(maxsize=1)
def get_llm():
    from langchain_groq import ChatGroq

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Set GROQ_API_KEY in .env before running the bot")
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0.2,
        max_retries=3,
    )


HOURS = {
    "monday": "9 am to 8 pm",
    "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm",
    "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm",
    "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm",
}

FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All our cakes have eggless versions at the same price.",
    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A message on the cake is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}


@lru_cache(maxsize=1)
def get_faq():
    import chromadb

    client = chromadb.PersistentClient(path="data/chroma")
    collection = client.get_or_create_collection(name="bekery_faq")
    collection.upsert(ids=list(FAQS), documents=list(FAQS.values()))
    return collection


@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of a menu item."""
    try:
        return f"{qty} x {item} = Rs {price(item, qty)}"
    except ValueError as exc:
        return f"{exc}. Menu: {', '.join(MENU)}."


@tool
def is_open(day: str) -> str:
    """Check bakery opening hours for a day of the week."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."


@tool
def search_faq(question: str) -> str:
    """Search bakery policies, not prices or opening hours."""
    results = get_faq().query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


@lru_cache(maxsize=1)
def get_sheet():
    import gspread

    sheet_id = os.getenv("SHEET_ID")
    if not sheet_id:
        raise RuntimeError("Set SHEET_ID in .env")
    credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "credentials.json")
    return gspread.service_account(filename=credentials).open_by_key(sheet_id).sheet1


def save_order(order: dict) -> None:
    """Append to Sheets; use the local CSV if Sheets is unavailable."""
    try:
        sheet = get_sheet()
        headers = sheet.row_values(1)
        if not headers:
            sheet.update("A1:G1", [list(ORDER_FIELDS)])
        elif headers[:len(ORDER_FIELDS)] != list(ORDER_FIELDS):
            raise ValueError(
                f"Sheet headings must be {', '.join(ORDER_FIELDS)}; "
                f"found {', '.join(headers)}"
            )
        sheet.append_row([order[field] for field in ORDER_FIELDS])
        log.info("sheets: row added for %s", order["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_order_csv(order)


def send_invoice_email(to: str, subject: str, body: str) -> bool:
    message = EmailMessage()
    message["From"] = os.environ["GMAIL_ADDRESS"]
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(message)
        log.info("gmail: invoice sent to customer")
        return True
    except Exception:
        log.exception("gmail: invoice delivery failed")
        return False
