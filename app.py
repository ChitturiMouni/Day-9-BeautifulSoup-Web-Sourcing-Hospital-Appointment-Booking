"""Command-line runner for the BeautifulSoup hospital table sourcing demo."""
from pathlib import Path
import json
from scraper import fetch_tables, save_tables

ROOT = Path(__file__).resolve().parent

def main():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    print("HOSPITAL APPOINTMENT BOOKING — PUBLIC OPD TABLE SOURCER")
    print("Target:", config["target_name"])
    result = fetch_tables(
        config["target_url"],
        config["allowed_domains"],
        timeout_seconds=config["timeout_seconds"],
        min_interval_seconds=config["min_interval_seconds"]
    )
    paths = save_tables(result, ROOT / config["output_directory"])
    print(f"HTTP status: {result.status_code}")
    print(f"Tables extracted: {len(result.tables)}")
    print(f"Fetch and parse time: {result.elapsed_seconds:.4f} seconds")
    for path, frame in zip(paths, result.tables):
        print(f"- {path.name}: {len(frame)} rows x {len(frame.columns)-1} source columns")

if __name__ == "__main__":
    main()
