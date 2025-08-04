import os
import logging
import httpx # We need to import httpx for making API calls
from fastapi import FastAPI, Request, Response, status
from dotenv import load_dotenv

# --- Basic Setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()
app = FastAPI()

# --- Configuration ---
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    logger.error("FATAL: TELEGRAM_BOT_TOKEN is not set in the .env file.")
    exit()

# --- NEW: Function to Send a Message ---
async def send_telegram_message(chat_id: int, text: str):
    """
    Sends a text message to a specific chat_id via the Telegram Bot API.
    """
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }

    # Use httpx for asynchronous requests
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload)
            # Raise an exception if the request was unsuccessful (e.g., 4xx or 5xx errors)
            response.raise_for_status()
            logger.info("Successfully sent reply to chat_id %s", chat_id)
        except httpx.HTTPStatusError as e:
            logger.error("Error sending Telegram message: %s - %s", e.response.status_code, e.response.text)
        except httpx.RequestError as e:
            logger.error("A network error occurred: %s", e)


# --- The Webhook Endpoint (Updated) ---
@app.post("/webhooks/telegram")
async def handle_telegram_update(request: Request):
    """
    This endpoint will receive all updates from Telegram and send a reply.
    """
    data = await request.json()
    logger.info("Received data from Telegram: %s", data)

    message = data.get("message")
    if message:
        chat = message.get("chat")
        text = message.get("text")

        if chat and text:
            chat_id = chat.get("id")
            message_text = text

            # Display the extracted information in your terminal
            print("-----------------------------------------")
            print(f"    Message Received!")
            print(f"   - Chat ID: {chat_id}")
            print(f"   - Text: '{message_text}'")
            print("-----------------------------------------")

            # --- MODIFICATION: Call the function to send a reply ---
            reply_text = "okay"
            await send_telegram_message(chat_id=chat_id, text=reply_text)

    return Response(status_code=status.HTTP_200_OK)