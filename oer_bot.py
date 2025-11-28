import asyncio
import urllib.parse

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

# ======================
# 1. Put your real token
# ======================
# <-- paste from BotFather, keep quotes
TOKEN = "8279857727:AAGX3_RFLljy1Xn6YOqofIpwz9zb2cFIIus"


# ============================
# 2. Helper: site-specific search
# ============================
def google_site_search(query: str, site: str, pdf_only: bool = False) -> str:
    """
    Build a Google search URL restricted to one site.
    If pdf_only=True, also filter for PDF files.
    """
    base = f"{query} site:{site}"
    if pdf_only:
        base += " filetype:pdf"
    q = urllib.parse.quote_plus(base)
    return f"https://www.google.com/search?q={q}"


# ============================
# 3. OER sources
# ============================
OER_SOURCES = [
    {
        "name": "OpenStax",
        "desc": "Free, peer-reviewed college textbooks (PDF & web).",
        "site": "openstax.org",
    },
    {
        "name": "Open Textbook Library",
        "desc": "Large catalogue of open textbooks, many as PDF.",
        "site": "open.umn.edu",
    },
    {
        "name": "LibreTexts",
        "desc": "Big open textbook and learning resource library.",
        "site": "libretexts.org",
    },
    {
        "name": "MIT OpenCourseWare (Online Textbooks)",
        "desc": "MIT course materials and many full textbooks.",
        "site": "ocw.mit.edu",
    },
]


# ============================
# 4. Keyboards (buttons)
# ============================

def main_keyboard() -> ReplyKeyboardMarkup:
    """
    Simple keyboard with quick-access commands.
    """
    keyboard = [
        [KeyboardButton("/book calculus"), KeyboardButton("/pdf calculus")],
        [KeyboardButton("/help")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ============================
# 5. Handlers
# ============================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Hey! 📚 I’m your Open Textbook Finder bot.\n\n"
        "I help you find legal, free textbooks and PDFs from open-access sources "
        "like OpenStax, Open Textbook Library, LibreTexts, and MIT OCW.\n\n"
        "Try commands like:\n"
        "/book calculus\n"
        "/pdf calculus\n"
        "/help\n\n"
        "You can also tap the buttons below."
    )
    await update.message.reply_text(text, reply_markup=main_keyboard())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Commands:\n"
        "/start - intro + show buttons\n"
        "/help - this help message\n"
        "/book <topic> - find open textbooks on that topic\n"
        "/pdf <topic>  - search for likely PDF textbooks (from OER sites)\n\n"
        "Note: I only point to open educational resources "
        "(no pirated/copyrighted textbooks)."
    )
    await update.message.reply_text(text, reply_markup=main_keyboard())


async def book_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Usage: /book linear algebra
    Returns general textbook links (not just PDFs).
    """
    if not context.args:
        await update.message.reply_text(
            "Please give me a topic, for example:\n"
            "/book data structures\n"
            "/book probability and statistics"
        )
        return

    query = " ".join(context.args).strip()

    lines = [
        f"Here are some legal, open-access textbook sources for: {query}\n"]

    for src in OER_SOURCES:
        search_url = google_site_search(query, src["site"], pdf_only=False)
        lines.append(
            f"- {src['name']}\n"
            f"  {src['desc']}\n"
            f"  {search_url}\n"
        )

    disclaimer = (
        "\nReminder: These links focus on open educational resources, "
        "but always check the license on each site. Avoid downloading or "
        "sharing copyrighted textbooks that are not explicitly free."
    )

    message = "\n".join(lines) + disclaimer

    await update.message.reply_text(message, disable_web_page_preview=False)


async def pdf_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Usage: /pdf linear algebra
    Returns Google search URLs that are filtered as filetype:pdf on OER sites.
    """
    if not context.args:
        await update.message.reply_text(
            "Please give me a topic, for example:\n"
            "/pdf linear algebra\n"
            "/pdf organic chemistry"
        )
        return

    query = " ".join(context.args).strip()

    lines = [f"Here are some likely PDF textbook sources for: {query}\n"]

    for src in OER_SOURCES:
        search_url = google_site_search(query, src["site"], pdf_only=True)
        lines.append(
            f"- {src['name']} (PDF-focused search)\n"
            f"  {src['desc']}\n"
            f"  {search_url}\n"
        )

    disclaimer = (
        "\nReminder: These searches try to find PDF files on open textbook sites. "
        "Always check the license on each resource and avoid copyrighted material "
        "that is not explicitly free."
    )

    message = "\n".join(lines) + disclaimer

    await update.message.reply_text(message, disable_web_page_preview=False)


# ============================
# 6. Main & event loop (Python 3.14 fix)
# ============================

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("book", book_command))
    app.add_handler(CommandHandler("pdf", pdf_command))

    print("Bot is running... Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    # Python 3.14: manually create and set an event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    main()
