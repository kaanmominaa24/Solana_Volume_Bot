import requests
import json
import os
from datetime import datetime

LAMPORTS_PER_SOL = 1_000_000_000
DATA_FILE = "previous_data.json"

# Threshold - itne SOL ka naya volume aaye to alert jayega
THRESHOLD_SOL = 0.01

# Track karne wali collection
collection_symbol = "okay_bears"

# ===== Telegram config - apni values daalo =====
BOT_TOKEN = "YAHA_APNA_TOKEN_DAALO"
CHAT_ID = "YAHA_APNA_CHAT_ID_DAALO"


def send_telegram_message(message):
    """Telegram pe alert message bhejta hai"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        response = requests.post(url, data=payload)
        if response.status_code != 200:
            print(f"Telegram error: {response.text}")
    except Exception as e:
        print(f"Telegram message bhejne mein error: {e}")


def get_collection_stats(symbol):
    """Magic Eden se collection ki current stats laata hai"""
    url = f"https://api-mainnet.magiceden.dev/v2/collections/{symbol}/stats"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error: API ne status code {response.status_code} diya")
        return None


def load_previous_data():
    """Pehle save ki gayi data file se purana data load karta hai"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_current_data(data):
    """Current data ko file mein save karta hai - agli baar ke liye"""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ============ MAIN LOGIC SHURU ============

print(f"Checking collection: {collection_symbol}")
print("-" * 40)

previous_data = load_previous_data()
current_stats = get_collection_stats(collection_symbol)

if current_stats:
    current_volume_all = current_stats.get("volumeAll", 0)
    current_volume_sol = current_volume_all / LAMPORTS_PER_SOL
    floor_price_sol = current_stats.get("floorPrice", 0) / LAMPORTS_PER_SOL

    print(f"Current total volume (all-time): {current_volume_sol:.4f} SOL")
    print(f"Current floor price: {floor_price_sol:.4f} SOL")

    if collection_symbol in previous_data:
        previous_volume_all = previous_data[collection_symbol]["volumeAll"]
        previous_volume_sol = previous_volume_all / LAMPORTS_PER_SOL

        volume_diff_sol = current_volume_sol - previous_volume_sol

        print(f"Previous total volume:           {previous_volume_sol:.4f} SOL")
        print(f"New volume since last check:     {volume_diff_sol:.4f} SOL")
        print(f"Threshold (alert limit):         {THRESHOLD_SOL} SOL")

        if volume_diff_sol >= THRESHOLD_SOL:
            print("\n🚨 ALERT! Significant volume change detect hua! Telegram bhej rahe hain...")

            alert_text = (
                f"🚨 Volume Alert: {collection_symbol}\n\n"
                f"New volume since last check: {volume_diff_sol:.4f} SOL\n"
                f"Total volume (all-time): {current_volume_sol:.2f} SOL\n"
                f"Floor price: {floor_price_sol:.4f} SOL\n"
                f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            send_telegram_message(alert_text)
        else:
            print("\n✅ Normal activity - koi significant change nahi.")

    else:
        print("\nYe pehli baar check ho rahi hai - is collection ka baseline set kar rahe hain.")

    previous_data[collection_symbol] = {
        "volumeAll": current_volume_all,
        "lastChecked": datetime.now().isoformat()
    }
    save_current_data(previous_data)
    print(f"\n(Data {DATA_FILE} mein save ho gaya)")

else:
    print("Stats fetch nahi ho saki - symbol check karo ya internet connection.")