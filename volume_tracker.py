import requests
import json
import os
from datetime import datetime

LAMPORTS_PER_SOL = 1_000_000_000
DATA_FILE = "previous_data.json"

# Ye "threshold" hai - agar itne SOL ka NAYA volume aaye to "significant" maana jayega
# Abhi testing ke liye chota rakha hai (0.01 SOL) taake aap easily test kar sakein
# Real use mein ise 5, 10, 50 SOL jaisa kuch rakhenge collection ke size ke hisaab se
THRESHOLD_SOL = 0.01

# Track karne wali collection ka symbol
collection_symbol = "okay_bears"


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
    return {}  # Agar file exist nahi karti (pehli baar chal rahi hai), khali dict do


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

    print(f"Current total volume (all-time): {current_volume_sol:.4f} SOL")

    # Check karo - kya is collection ka purana data maujood hai?
    if collection_symbol in previous_data:
        previous_volume_all = previous_data[collection_symbol]["volumeAll"]
        previous_volume_sol = previous_volume_all / LAMPORTS_PER_SOL

        # Difference nikalo - kitna NAYA volume aaya hai last check se
        volume_diff_sol = current_volume_sol - previous_volume_sol

        print(f"Previous total volume:           {previous_volume_sol:.4f} SOL")
        print(f"New volume since last check:     {volume_diff_sol:.4f} SOL")
        print(f"Threshold (alert limit):         {THRESHOLD_SOL} SOL")

        if volume_diff_sol >= THRESHOLD_SOL:
            print(f"\n🚨 ALERT! Significant volume change detect hua!")
            print(f"   {collection_symbol} mein {volume_diff_sol:.4f} SOL ka naya trading hua hai!")
        else:
            print("\n✅ Normal activity - koi significant change nahi.")

    else:
        print("\nYe pehli baar check ho rahi hai - is collection ka baseline set kar rahe hain.")
        print("Agli baar script chalayenge to comparison hoga.")

    # Naya data save kar do - agli baar ke liye
    previous_data[collection_symbol] = {
        "volumeAll": current_volume_all,
        "lastChecked": datetime.now().isoformat()
    }
    save_current_data(previous_data)
    print(f"\n(Data {DATA_FILE} mein save ho gaya - agli run mein use hoga)")

else:
    print("Stats fetch nahi ho saki - symbol check karo ya internet connection.")
    