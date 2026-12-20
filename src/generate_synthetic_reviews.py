
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

REAL_FILE = Path(__file__).resolve().parent.parent / "data" / "real_reviews_from_kaspi_kz.json"
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "data" / "synth" / "synthetic_reviews_from_kaspi_kz.json"
NUM_REVIEWS = 500
SEED = 42

REVIEWER_NAMES = [
    "Айдана", "Нурлан", "Светлана", "Данияр", "Жанна", "Ерлан", "Ольга",
    "Бекзат", "Мадина", "Виктор", "Сауле", "Тимур", "Алия", "Марат",
    "Гульмира", "Арман", "Наталья", "Асхат", "Карина", "Бауыржан",
    "Елена", "Нурбол", "Айгерим", "Денис", "Лаззат", "Серик", "Ирина",
    "Жандос", "Камила", "Руслан",
]

# "" entries let a review sometimes skip the opener/closer for variety.
OPENERS = [
    "Очень разочарован(а) покупкой.",
    "Не ожидал(а) такого разочарования.",
    "Жаль, что не почитал(а) отзывы заранее.",
    "Качество оставляет желать лучшего.",
    "Думал(а), что это выгодная покупка, но нет.",
    "После получения заказа сразу расстроился(ась).",
    "Такого не ожидал(а) от этого магазина.",
    "Покупка полностью разочаровала.",
    "", "", "",
]

# Complaints that fit any product, used as a fallback and mixed into every category.
GENERIC_PROBLEMS = [
    "пришёл с явным браком",
    "упаковка была повреждена при доставке",
    "товар пришёл с опозданием на {days} дней",
    "продавец вообще не отвечает на сообщения",
    "по факту качество намного хуже, чем заявлено",
    "это просто подделка, а не оригинал",
]

# Complaints tailored to a product category, picked by matching keywords
# against the product name, so the review text fits the kind of product.
CATEGORY_PROBLEMS = {
    "electronics": [
        "товар сломался уже через {days} дней использования",
        "батарея очень быстро садится, едва хватает на день",
        "постоянно зависает и перезагружается без причины",
        "не подключается стабильно, связь постоянно обрывается",
        "звук очень тихий и с сильными помехами",
    ],
    "appliances": [
        "перестал включаться уже через {days} дней",
        "сильно шумит при работе, намного громче, чем в описании",
        "нагревается неравномерно и работает плохо",
        "пластик сильно пахнет при первом использовании",
        "детали быстро разболтались и начали дребезжать",
    ],
    "furniture": [
        "при сборке не хватило нужных деталей и крепежей",
        "конструкция шатается и скрипит при малейшей нагрузке",
        "материал оказался очень дешёвым и хлипким",
        "цвет сильно отличается от фото на сайте",
        "за несколько дней использования появились трещины",
    ],
    "cosmetics": [
        "запах очень резкий и быстро выветривается",
        "вызвало сильное раздражение кожи",
        "эффект от применения практически нулевой",
        "текстура слишком жирная и неприятная",
        "расход очень большой, хватает всего на пару применений",
    ],
    "toys": [
        "сломалась уже в первый день игры",
        "батарейки в комплекте не было",
        "перестала реагировать на пульт управления",
        "детали отвалились после пары часов использования",
    ],
}

CATEGORY_KEYWORDS = {
    "electronics": [
        "usb", "батаре", "зарядн", "кабель", "клавиатур", "мыш", "наушник",
        "ноутбук", "микрофон", "колонк", "телефон", "аккумулятор", "попсокет",
        "патч-корд", "стабилизатор", "чехол", "флеш", "штатив", "карта памяти",
    ],
    "appliances": ["аэрогриль", "вафельниц", "кофемашин", "пылесос", "отпариватель", "пароочист", "электрочайник"],
    "furniture": ["вешалка", "диван", "матрас", "кресл", "шкаф", "кронштейн"],
    "cosmetics": ["крем", "парфюм", "спрей", "зубная щетка", "подгузник"],
    "toys": ["машинка", "радиоуправлен"],
}


def get_problem_pool(product_name: str) -> list:
    name_lower = product_name.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in name_lower for keyword in keywords):
            return CATEGORY_PROBLEMS[category] + GENERIC_PROBLEMS
    return GENERIC_PROBLEMS

CLOSERS = [
    "Не рекомендую к покупке.",
    "Больше никогда не закажу у этого продавца.",
    "Жалею, что потратил(а) деньги.",
    "Подумайте дважды перед покупкой.",
    "Буду оформлять возврат.",
    "Очень обидно за потраченные деньги.",
    "Крайне не советую этот товар.",
    "", "", "",
]


def random_date() -> str:
    start = datetime(2022, 1, 1)
    end = datetime(2026, 12, 31)
    offset = random.randint(0, (end - start).days)
    return (start + timedelta(days=offset)).strftime("%Y-%m-%d")


def generate_review_text(product_name: str) -> str:
    problem = random.choice(get_problem_pool(product_name)).format(days=random.choice([2, 3, 5, 7, 10, 14]))
    problem = problem[0].upper() + problem[1:] + "."
    parts = [random.choice(OPENERS), problem, random.choice(CLOSERS)]
    return " ".join(part for part in parts if part)


def main() -> None:
    random.seed(SEED)
    real_reviews = json.loads(REAL_FILE.read_text(encoding="utf-8"))
    products = sorted({(r["product_name"], r["price_tenge"]) for r in real_reviews})

    dataset = []
    for i in range(1, NUM_REVIEWS + 1):
        product_name, price_tenge = random.choice(products)
        dataset.append(
            {
                "id": i,
                "product_name": product_name,
                "price_tenge": price_tenge,
                "reviewer": random.choice(REVIEWER_NAMES),
                "date": random_date(),
                "review": generate_review_text(product_name),
                "label": "negative",
                "source": "synthetic",
            }
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)

    print(f"Generated {len(dataset)} synthetic reviews -> {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
