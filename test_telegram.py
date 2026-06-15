import requests

# Yahan apna BotFather se mila TOKEN aur getUpdates se mila CHAT_ID daalo
BOT_TOKEN = "YAHA_APNA_TOKEN_DAALO"
CHAT_ID = "YAHA_APNA_CHAT_ID_DAALO"


def send_telegram_message(message):
    """Telegram Bot API ko ek POST request bhejta hai - message deliver karne ke liye"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }
    response = requests.post(url, data=payload)

    if response.status_code == 200:
        print("✅ Message bhej diya gaya! Apna Telegram check karo.")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)


send_telegram_message("✅ Solana Volume Bot setup successful! Ye ek test message hai.")