"""
Convert raw Kaspi.kz review dumps (data/raw/*.txt) into a single JSON dataset
(data/real_reviews_from_kaspi_kz.json).

Each raw file starts with the product name and price, followed by review
blocks:
    <Reviewer name>
    <Review date, DD.MM.YYYY>
    Комментарий: <text>        (sometimes Достоинства:/Недостатки: instead)
    (blank line)
    <N> человек(а) посчитал(и) отзыв полезным
"""
import json
import re
from datetime import datetime
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "train" / "real_reviews_from_kaspi_kz.json"

HELPFUL_LINE = re.compile(r"\n\d+ человек\(а\) посчитал\(и\) отзыв полезным\n?")
LABEL_PREFIX = re.compile(r"^(Достоинства|Недостатки|Комментарий):\s*")


def parse_price(price_line: str) -> int:
    """Turn "8 003 ₸" into 8003."""
    return int(re.sub(r"\D", "", price_line))


def parse_date(date_str: str) -> str:
    """Turn "16.12.2026" into "2026-12-16" (ISO 8601)."""
    return datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")


def parse_file(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    product_name = lines[0].strip()
    price_tenge = parse_price(lines[1])
    body = "\n".join(lines[2:]).lstrip("\n")

    reviews = []
    for block in HELPFUL_LINE.split(body):
        block_lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(block_lines) < 3:
            continue  # trailing empty chunk after the last review

        reviewer, date, *text_lines = block_lines
        review = " ".join(LABEL_PREFIX.sub("", line) for line in text_lines)

        reviews.append(
            {
                "product_name": product_name,
                "price_tenge": price_tenge,
                "reviewer": reviewer,
                "date": parse_date(date),
                "review": review,
                "label": "negative",
                "source": "real",
            }
        )
    return reviews


def main() -> None:
    all_reviews = []
    for file_path in sorted(RAW_DIR.glob("*.txt")):
        all_reviews.extend(parse_file(file_path))

    dataset = [{"id": i, **review} for i, review in enumerate(all_reviews, start=1)]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"Parsed {len(all_reviews)} reviews -> {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
