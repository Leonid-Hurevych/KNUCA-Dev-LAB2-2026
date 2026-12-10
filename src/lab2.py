# Лабораторна робота №2. Створення та використання функцій, реалізація рекурсії
# Варіант: 1
# ПІБ: Гуревич Леонід Олександрович

from functools import reduce, lru_cache
from typing import Callable, Dict, List, Tuple

Expense = Dict[str, object]

# ---------------------------------------------------------------------------
# 1. Звичайні функції
# ---------------------------------------------------------------------------


def parse_positive_number(text: str) -> float:
    """Перетворює рядок на додатне число; інакше генерує ValueError.

    Args:
        text (str): Введений користувачем текст.

    Returns:
        float: Додатне число.
    """
    value = float(text.replace(",", "."))
    if value <= 0:
        raise ValueError("Число має бути більшим за нуль.")
    return value


def calculate_percentage(part: float, total: float) -> float:
    """Повертає, скільки відсотків становить part від total.

    Args:
        part (float): Частина.
        total (float): Ціле (не може бути 0).

    Returns:
        float: Відсоток від 0 до 100 (і більше, якщо part > total).
    """
    if total == 0:
        return 0.0
    return part / total * 100


# ---------------------------------------------------------------------------
# 2. Функція з параметрами за замовчуванням
# ---------------------------------------------------------------------------


def compound_interest(principal: float, annual_rate: float,
                      years: int = 1, periods_per_year: int = 12) -> float:
    """Розраховує суму депозиту зі складними відсотками.

    Args:
        principal (float): Початкова сума.
        annual_rate (float): Річна ставка у відсотках.
        years (int, optional): Термін у роках. За замовчуванням 1.
        periods_per_year (int, optional): Скільки разів на рік нараховуються
            відсотки. За замовчуванням 12 (щомісяця).

    Returns:
        float: Підсумкова сума.
    """
    rate = annual_rate / 100 / periods_per_year
    return principal * (1 + rate) ** (periods_per_year * years)


# ---------------------------------------------------------------------------
# 3. Функція зі змінною кількістю аргументів
# ---------------------------------------------------------------------------


def average_expense(*amounts: float) -> float:
    """Обчислює середню суму з довільної кількості значень.

    Args:
        *amounts (float): Суми витрат.

    Returns:
        float: Середнє значення (0, якщо значень немає).
    """
    return sum(amounts) / len(amounts) if amounts else 0.0


# ---------------------------------------------------------------------------
# 4. Лямбда-функції
# ---------------------------------------------------------------------------

# Конвертація гривні в долари (курс можна змінити)
uah_to_usd = lambda amount, rate=41.5: round(amount / rate, 2)
# Ціна з урахуванням ПДВ
with_vat = lambda amount, vat=0.2: round(amount * (1 + vat), 2)

# ---------------------------------------------------------------------------
# 5. Рекурсивна функція з мемоізацією (задача про рюкзак)
# ---------------------------------------------------------------------------


def plan_purchases(wishlist: List[Tuple[str, int, int]],
                   budget: int) -> Tuple[int, List[str]]:
    """Рекурсивно обирає покупки з максимальною сумарною важливістю в межах бюджету.

    Для кожної покупки розглядаються два варіанти: взяти або пропустити.
    Мемоізація (lru_cache) запобігає повторним обчисленням, а глибина
    рекурсії не перевищує кількості покупок у списку.

    Args:
        wishlist (List[Tuple[str, int, int]]): Список (назва, ціна, важливість).
        budget (int): Доступний бюджет.

    Returns:
        Tuple[int, List[str]]: Сумарна важливість і назви обраних покупок.
    """

    @lru_cache(maxsize=None)
    def best(index: int, left: int) -> Tuple[int, Tuple[int, ...]]:
        if index == len(wishlist):  # базовий випадок
            return 0, ()
        skip = best(index + 1, left)  # рекурсивний випадок: пропустити
        _, cost, priority = wishlist[index]
        if cost <= left:  # рекурсивний випадок: купити
            value, chosen = best(index + 1, left - cost)
            if value + priority > skip[0]:
                return value + priority, (index,) + chosen
        return skip

    total_priority, indexes = best(0, budget)
    return total_priority, [wishlist[i][0] for i in indexes]


# ---------------------------------------------------------------------------
# 6. Функціональне програмування: map / filter / reduce + функції вищого порядку
# ---------------------------------------------------------------------------


def apply_to_expenses(data: List[Expense], func: Callable[[float], float]) -> List[Expense]:
    """Функція вищого порядку: застосовує func до суми кожної витрати.

    Args:
        data (List[Expense]): Список витрат.
        func (Callable[[float], float]): Функція перетворення суми.

    Returns:
        List[Expense]: Новий список із перетвореними сумами.
    """
    return list(map(lambda item: {**item, "amount": func(item["amount"])}, data))


def make_category_filter(category: str) -> Callable[[Expense], bool]:
    """Функція вищого порядку (замикання): повертає предикат для категорії.

    Args:
        category (str): Назва категорії.

    Returns:
        Callable[[Expense], bool]: Функція-предикат для filter.
    """
    return lambda item: item["category"].lower() == category.lower()


def total_amount(data: List[Expense]) -> float:
    """Сума всіх витрат (reduce)."""
    return reduce(lambda acc, item: acc + item["amount"], data, 0.0)


def totals_by_category(data: List[Expense]) -> Dict[str, float]:
    """Сума витрат за категоріями (reduce зі словником)."""

    def add(acc: Dict[str, float], item: Expense) -> Dict[str, float]:
        return {**acc, item["category"]: acc.get(item["category"], 0.0) + item["amount"]}

    return reduce(add, data, {})


# Набір даних (20 елементів)
def create_expenses() -> List[Expense]:
    """Повертає тестовий набір із 20 витрат."""
    raw = [
        ("2025-03-01", "Продукти", 850.50, "Супермаркет"),
        ("2025-03-02", "Транспорт", 120.00, "Проїзд"),
        ("2025-03-03", "Розваги", 400.00, "Кіно"),
        ("2025-03-04", "Комунальні", 2300.00, "Світло, вода, газ"),
        ("2025-03-05", "Продукти", 430.20, "Ринок"),
        ("2025-03-06", "Здоров'я", 650.00, "Аптека"),
        ("2025-03-07", "Одяг", 1800.00, "Куртка"),
        ("2025-03-08", "Транспорт", 95.00, "Метро"),
        ("2025-03-09", "Розваги", 250.00, "Кафе"),
        ("2025-03-10", "Продукти", 1020.75, "Супермаркет"),
        ("2025-03-11", "Освіта", 1500.00, "Онлайн-курс"),
        ("2025-03-12", "Транспорт", 300.00, "Таксі"),
        ("2025-03-13", "Продукти", 560.00, "Супермаркет"),
        ("2025-03-14", "Розваги", 900.00, "Концерт"),
        ("2025-03-15", "Здоров'я", 1200.00, "Стоматолог"),
        ("2025-03-16", "Одяг", 750.00, "Взуття"),
        ("2025-03-17", "Комунальні", 450.00, "Інтернет, зв'язок"),
        ("2025-03-18", "Продукти", 390.90, "Пекарня"),
        ("2025-03-19", "Освіта", 320.00, "Підручники"),
        ("2025-03-20", "Транспорт", 1100.00, "Пальне"),
    ]
    return [{"date": d, "category": c, "amount": a, "description": n} for d, c, a, n in raw]


# ---------------------------------------------------------------------------
# 7. Інтерактивна програма
# ---------------------------------------------------------------------------

WISHLIST = [
    ("Ноутбук", 25000, 10),
    ("Навушники", 3000, 6),
    ("Курс англійської", 6000, 8),
    ("Спортивний абонемент", 4000, 7),
    ("Смартфон", 18000, 9),
    ("Рюкзак", 1500, 4),
    ("Книги", 1200, 5),
    ("Планшет", 12000, 6),
]


def print_expenses(data: List[Expense]) -> None:
    """Виводить таблицю витрат."""
    print(f"{'Дата':<12}{'Категорія':<13}{'Сума, грн':>11}  Опис")
    for item in data:
        print(f"{item['date']:<12}{item['category']:<13}{item['amount']:>11.2f}  {item['description']}")


def add_expense(data: List[Expense]) -> None:
    """Запитує в користувача нову витрату та додає її до списку."""
    date = input("Дата (РРРР-ММ-ДД): ").strip()
    parts = date.split("-")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError("Невірний формат дати.")
    category = input("Категорія: ").strip()
    if not category:
        raise ValueError("Категорія не може бути порожньою.")
    amount = parse_positive_number(input("Сума, грн: "))
    description = input("Опис: ").strip()
    data.append({"date": date, "category": category, "amount": amount, "description": description})
    print("Витрату додано.")


def show_menu() -> None:
    print("\n=== Облік особистих фінансів ===")
    print("1. Показати витрати")
    print("2. Додати витрату")
    print("3. Витрати за категорією (filter)")
    print("4. Загальна та середня сума (reduce)")
    print("5. Витрати в доларах (map + lambda)")
    print("6. Підсумок за категоріями")
    print("7. Калькулятор депозиту (складні відсотки)")
    print("8. Планування покупок (рекурсія)")
    print("0. Вийти")


def main() -> None:
    expenses = create_expenses()
    print("Вітаємо в програмі аналізу особистих фінансів!")

    while True:
        show_menu()
        try:
            choice = int(input("Ваш вибір: "))

            if choice == 1:
                print_expenses(expenses)

            elif choice == 2:
                add_expense(expenses)

            elif choice == 3:
                category = input("Введіть категорію: ").strip()
                found = list(filter(make_category_filter(category), expenses))
                if found:
                    print_expenses(found)
                    print(f"Разом: {total_amount(found):.2f} грн")
                else:
                    print("Витрат у цій категорії не знайдено.")

            elif choice == 4:
                amounts = [item["amount"] for item in expenses]
                print(f"Загальна сума: {total_amount(expenses):.2f} грн")
                print(f"Середня витрата: {average_expense(*amounts):.2f} грн")

            elif choice == 5:
                usd = apply_to_expenses(expenses, uah_to_usd)
                for item in usd[:10]:
                    print(f"{item['date']}  {item['category']:<12}{item['amount']:>8.2f} $")
                print("(показано перші 10 записів)")

            elif choice == 6:
                total = total_amount(expenses)
                for cat, value in sorted(totals_by_category(expenses).items(), key=lambda p: -p[1]):
                    print(f"{cat:<12}{value:>10.2f} грн  ({calculate_percentage(value, total):.1f}%)")

            elif choice == 7:
                principal = parse_positive_number(input("Початкова сума, грн: "))
                rate = parse_positive_number(input("Річна ставка, %: "))
                years_text = input("Термін, років (Enter = 1): ").strip()
                years = int(years_text) if years_text else 1
                if years <= 0:
                    raise ValueError("Термін має бути додатним.")
                result = compound_interest(principal, rate, years)
                print(f"Через {years} р. на рахунку буде {result:.2f} грн "
                      f"(прибуток {result - principal:.2f} грн)")

            elif choice == 8:
                budget = int(parse_positive_number(input("Ваш бюджет, грн: ")))
                print("Список бажань:")
                for name, cost, priority in WISHLIST:
                    print(f"  {name:<22}{cost:>7} грн, важливість {priority}")
                value, chosen = plan_purchases(WISHLIST, budget)
                if chosen:
                    print(f"Оптимальний набір: {', '.join(chosen)} (сумарна важливість {value})")
                else:
                    print("За такого бюджету жодна покупка недоступна.")

            elif choice == 0:
                print("Дякуємо за використання програми!")
                break

            else:
                print("Невірний вибір. Спробуйте ще раз.")

        except ValueError as error:
            print(f"Помилка введення: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nПрограму завершено.")
            break


if __name__ == "__main__":
    main()
