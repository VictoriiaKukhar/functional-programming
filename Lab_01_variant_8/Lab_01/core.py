from typing import Callable, TypedDict


class Transaction(TypedDict):
    id: int
    type: str
    amount: float
    currency: str
    status: str


class ProcessedTransaction(Transaction, total=False):
    converted_amount: float
    commission: float
    final_amount: float


# Функція отримує валюту і повертає курс до гривні.
RateFn = Callable[[str], float]

# Функція отримує суму і повертає комісію.
CommissionFn = Callable[[float], float]

# Функція перевіряє, чи проходить сума мінімальний поріг.
FilterFn = Callable[[float], bool]


def is_successful(transaction: Transaction) -> bool:
    """Перевіряє, чи транзакція успішна."""
    return transaction["status"] == "success"


def convert_amount(amount: float, currency: str, get_rate: RateFn) -> float:
    """Переводить суму транзакції у гривні."""
    return amount * get_rate(currency)


def calculate_commission(amount: float, commission_fn: CommissionFn) -> float:
    """Обчислює комісію для суми у гривнях."""
    return commission_fn(amount)


def add_calculation(
    transaction: Transaction,
    converted_amount: float,
    commission: float,
) -> ProcessedTransaction:
    """Створює новий словник із результатами розрахунку."""
    return {
        **transaction,
        "converted_amount": round(converted_amount, 2),
        "commission": round(commission, 2),
        "final_amount": round(converted_amount - commission, 2),
    }


def make_transaction_processor(
    *,
    get_rate: RateFn,
    commission_fn: CommissionFn,
    accept: FilterFn,
) -> Callable[[list[Transaction]], dict[str, object]]:
    """Створює обробник транзакцій із заданими правилами."""

    def process(transactions: list[Transaction]) -> dict[str, object]:
        processed: list[ProcessedTransaction] = []

        for transaction in transactions:
            if not is_successful(transaction):
                continue

            converted = convert_amount(
                transaction["amount"],
                transaction["currency"],
                get_rate,
            )

            if not accept(converted):
                continue

            commission = calculate_commission(converted, commission_fn)
            processed.append(add_calculation(transaction, converted, commission))

        total = sum(item["final_amount"] for item in processed)

        return {
            "count": len(processed),
            "total": round(total, 2),
            "transactions": processed,
        }

    return process
