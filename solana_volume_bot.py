import requests
import json
import os
import time
from datetime import datetime

LAMPORTS_PER_SOL = 1_000_000_000
DATA_FILE = "previous_data.json"

# Threshold - itne SOL ka naya volume aaye to alert jayega
THRESHOLD_SOL = 0.01

# Har kitne minute baad check kare
CHECK_INTERVAL_MINUTES = 10

# Track karne wali collections - jitni chahiye add kar do
COLLECTIONS = ["okay_bears", "degods", "mad_lads"]

# Telegram config
BOT_TOKEN = "YAHA_APNA_TOKEN_DAALO"
CHAT_ID = "YAHA_APNA_CHAT_ID_DAALO"


def send_telegram_message(message):
    """Telegram pe alert message bhejta hai"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code != 200:
            print(f"  Telegram error: {response.text}")
    except Exception as e:
        print(f"  Telegram message bhejne mein error: {e}")


def get_collection_stats(symbol):
    """Magic Eden se collection ki current stats laata hai"""
    url = f"https://api-mainnet.magiceden.dev/v2/collections/{symbol}/stats"
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"  API error: status code {response.status_code}")
        return None


def load_previous_data():
    """Pehle save ki gayi data file se purana data load karta hai"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_current_data(data):
    """Current data ko file mein save karta hai"""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def check_collection(symbol, previous_data):
    """Ek collection check karta hai, zaroorat ho to alert bhejta hai,
    aur updated previous_data return karta hai"""

    current_stats = get_collection_stats(symbol)
    if not current_stats:
        print(f"  [{symbol}] Stats fetch nahi ho saki, skip kar rahe hain.")
        return previous_data

    current_volume_all = current_stats.get("volumeAll", 0)
    current_volume_sol = current_volume_all / LAMPORTS_PER_SOL
    floor_price_sol = current_stats.get("floorPrice", 0) / LAMPORTS_PER_SOL

    if symbol in previous_data:
        previous_volume_sol = previous_data[symbol]["volumeAll"] / LAMPORTS_PER_SOL
        volume_diff_sol = current_volume_sol - previous_volume_sol

        print(f"  [{symbol}] Volume: {current_volume_sol:.2f} SOL | "
              f"New since last check: {volume_diff_sol:.4f} SOL | "
              f"Floor: {floor_price_sol:.3f} SOL")

        if volume_diff_sol >= THRESHOLD_SOL:
            print(f"  [{symbol}] 🚨 ALERT! Significant volume change!")
            alert_text = (
                f"🚨 Volume Alert: {symbol}\n\n"
                f"New volume since last check: {volume_diff_sol:.4f} SOL\n"
                f"Total volume (all-time): {current_volume_sol:.2f} SOL\n"
                f"Floor price: {floor_price_sol:.4f} SOL\n"
                f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            send_telegram_message(alert_text)
    else:
        print(f"  [{symbol}] Baseline set kar rahe hain (pehli baar check).")

    # Updated data save karne ke liye
    previous_data[symbol] = {
        "volumeAll": current_volume_all,
        "lastChecked": datetime.now().isoformat()
    }
    return previous_data


def main():
    print("=" * 55)
    print("Solana Volume Bot shuru ho gaya")
    print(f"Tracking: {', '.join(COLLECTIONS)}")
    print(f"Check interval: har {CHECK_INTERVAL_MINUTES} minute")
    print(f"Threshold: {THRESHOLD_SOL} SOL")
    print("Rokne ke liye Ctrl+C dabao")
    print("=" * 55)

    while True:
        previous_data = load_previous_data()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n--- Check time: {timestamp} ---")

        for symbol in COLLECTIONS:
            try:
                previous_data = check_collection(symbol, previous_data)
            except Exception as e:
                print(f"  [{symbol}] Unexpected error: {e}")

        save_current_data(previous_data)

        print(f"\nAgla check {CHECK_INTERVAL_MINUTES} minute baad...")
        time.sleep(CHECK_INTERVAL_MINUTES * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBot rok diya gaya (Ctrl+C). Alvida!")
        