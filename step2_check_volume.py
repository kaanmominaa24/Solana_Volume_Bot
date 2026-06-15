import requests

# Collection ka "symbol" yahan daalo - Magic Eden URL se milta hai
# Misal: https://magiceden.io/marketplace/okay_bears -> "okay_bears"
collection_symbol = "okay_bears"

url = f"https://api-mainnet.magiceden.dev/v2/collections/{collection_symbol}/stats"

response = requests.get(url)

# Agar request kamyab hui (status code 200 = OK)
if response.status_code == 200:
    data = response.json()
    print("Pura response (raw data):")
    print(data)

    # Lamports ko SOL mein convert karne ke liye 1,000,000,000 se divide karte hain
    LAMPORTS_PER_SOL = 1_000_000_000

    floor_price_sol = data.get("floorPrice", 0) / LAMPORTS_PER_SOL
    volume_all_sol = data.get("volumeAll", 0) / LAMPORTS_PER_SOL
    listed_count = data.get("listedCount", 0)

    print("\n--- Saaf saaf (readable) ---")
    print(f"Collection: {collection_symbol}")
    print(f"Floor Price: {floor_price_sol} SOL")
    print(f"Total Volume (all-time): {volume_all_sol} SOL")
    print(f"Currently Listed: {listed_count} NFTs")

else:
    print(f"Kuch ghalat hua! Status code: {response.status_code}")
    print("Symbol check karo - shayad galat hai ya collection exist nahi karti.")
    