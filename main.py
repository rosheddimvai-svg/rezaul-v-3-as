import os
from fastapi import FastAPI
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.types import WebAppInfo, KeyboardButton, ReplyKeyboardMarkup

# Bot Token
BOT_TOKEN = os.getenv("BOT_TOKEN", "8465301969:AAEbRo0YQmjyiuqWNtdbq7tWgtoj-WSRAqc")

# Allowed Channels
ALLOWED_CHANNELS = [
    -1002997475093,  # channel 1
    -1003012501049,  # channel 2
    -1002323042564   # private channel
]

WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "https://your-app.onrender.com")
WEBHOOK_PATH = f"/webhook/{BOT_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

WEBAPP_HOST = "0.0.0.0"
WEBAPP_PORT = int(os.getenv("PORT", 8000))

# Init Bot
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()


# --- Helper: Check membership ---
async def is_user_allowed(user_id: int) -> bool:
    for channel_id in ALLOWED_CHANNELS:
        try:
            member = await bot.get_chat_member(channel_id, user_id)
            if member.status in ("member", "administrator", "creator"):
                return True
        except Exception:
            continue
    return False


# --- Handlers ---
@dp.message(commands=["start"])
async def start_cmd(message: types.Message):
    uid = message.from_user.id
    if await is_user_allowed(uid):
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(
                text="Open Mini App",
                web_app=WebAppInfo(url="https://dk-win-as-vip-hack.netlify.app/")
            )]],
            resize_keyboard=True
        )
        await message.answer("✅ আপনার অ্যাক্সেস আছে। নিচের বাটন ক্লিক করুন:", reply_markup=kb)
    else:
        await message.answer("🚫 দুঃখিত, আপনি অনুমোদিত চ্যানেলগুলোর মেম্বার নন।")


# --- FastAPI app ---
app = FastAPI()


@app.on_event("startup")
async def on_startup():
    await bot.set_webhook(WEBHOOK_URL)


@app.on_event("shutdown")
async def on_shutdown():
    await bot.delete_webhook()


@app.get("/webapp")
async def webapp_page():
    return '''<html>
      <head><title>My Mini App</title></head>
      <body>
        <h2>🚀 Private Mini App</h2>
        <p>এখানে আপনার Netlify লিঙ্ক ইন্টিগ্রেট করা আছে।</p>
        <a href="https://dk-win-as-vip-hack.netlify.app/" target="_blank">Open Mini App</a>
      </body>
    </html>'''


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=WEBAPP_HOST, port=WEBAPP_PORT, reload=False)
