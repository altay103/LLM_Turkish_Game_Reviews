"""
Steam Oyun Yorumlari - Turkce Filtreli Scraper
API Dokumanı: https://partner.steamgames.com/doc/store/getreviews

Kullanim:
  python steam_scraper.py --appid 730 --max 500
  python steam_scraper.py --appid 570 --max 1000

Ornek uygulama ID'leri (populer Turkce yorumlu oyunlar):
  730  - Counter-Strike 2
  570  - Dota 2
  252490 - Rust
  322330 - Don't Starve Together
  1086940 - Baldur's Gate 3
"""

import requests, json, time, argparse, csv, os

BASE_URL = "https://store.steampowered.com/appreviews/{appid}"
HEADERS  = {"User-Agent": "Mozilla/5.0"}

def fetch_reviews(appid: int, max_reviews: int = 500, language: str = "turkish"):
    reviews = []
    cursor  = "*"
    page    = 0

    while len(reviews) < max_reviews:
        params = {
            "json":           1,
            "filter":         "recent",
            "language":       language,
            "cursor":         cursor,
            "review_type":    "all",
            "purchase_type":  "all",
            "num_per_page":   100,
        }
        try:
            resp = requests.get(
                BASE_URL.format(appid=appid),
                params=params,
                headers=HEADERS,
                timeout=10
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"[!] Hata (cursor={cursor}): {e}")
            break

        batch = data.get("reviews", [])
        if not batch:
            break

        for r in batch:
            reviews.append({
                "text":           r["review"],
                "voted_up":       r["voted_up"],
                "playtime_hours": r.get("author", {}).get("playtime_forever", 0) // 60,
                "appid":          appid,
            })

        cursor = data.get("cursor", None)
        page  += 1
        print(f"  Sayfa {page}: {len(batch)} yorum alindi (toplam: {len(reviews)})")

        if not cursor or cursor == "*":
            break
        time.sleep(1.5)  # rate limit

    return reviews[:max_reviews]


def save_reviews(reviews: list, output_path: str):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "voted_up", "playtime_hours", "appid"])
        writer.writeheader()
        writer.writerows(reviews)
    print(f"Kaydedildi: {output_path} ({len(reviews)} yorum)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--appid",  type=int, required=True)
    parser.add_argument("--max",    type=int, default=500)
    parser.add_argument("--output", default="../../data/raw/steam_reviews.csv")
    args = parser.parse_args()

    print(f"Steam App ID {args.appid} icin Turkce yorumlar cekiliyor...")
    reviews = fetch_reviews(args.appid, args.max)
    save_reviews(reviews, args.output)


if __name__ == "__main__":
    main()
