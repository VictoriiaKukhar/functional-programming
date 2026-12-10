from __future__ import annotations

from pathlib import Path

from lab07 import rank_tracks


def main() -> None:
    base = Path(__file__).resolve().parent
    json_path = base / "sample_data.json"
    csv_path = base / "sample_data.csv"

    print("=== Lab 7 Variant 8: Music Catalog (Rock Top-3) ===")
    json_dicts, json_models = rank_tracks(json_path, genre="rock", top_n=3)
    print("From sample_data.json:")
    for rank_idx, item in enumerate(json_dicts, start=1):
        print(f"  {rank_idx}. {item['title']} — {item['artist']} ({item['plays']} plays)")

    csv_dicts, _ = rank_tracks(csv_path, genre="rock", top_n=3)
    print("Matches count from sample_data.csv:", len(csv_dicts))
    print("Rank comparison (1st <= 2nd):", json_models[0] <= json_models[1])


if __name__ == "__main__":
    main()
