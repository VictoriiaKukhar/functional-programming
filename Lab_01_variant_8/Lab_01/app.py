from core import make_transaction_processor


def get_rate(currency: str) -> float:
    """Повертає курс валюти до гривні."""
    rates = {
        "UAH": 1.0,
        "USD": 41.0,
        "EUR": 44.0,
    }
    if currency not in rates:
        raise ValueError(f"Невідома валюта: {currency}")
    return rates[currency]


def calculate_fee(amount: float) -> float:
    """Комісія становить 1% від суми."""
    return amount * 0.01


def minimum_amount(amount: float) -> bool:
    """Залишаємо транзакції від 100 гривень."""
    return amount >= 100


def run(transactions: list[dict]) -> dict[str, object]:
    processor = make_transaction_processor(
        get_rate=get_rate,
        commission_fn=calculate_fee,
        accept=minimum_amount,
    )
    return processor(transactions)


def render_report(result: dict[str, object]) -> None:
    """Виводить готовий результат на екран."""
    print("Успішні транзакції:")
    for transaction in result["transactions"]:
        print(
            f'ID: {transaction["id"]}; '
            f'{transaction["amount"]} {transaction["currency"]} -> '
            f'{transaction["converted_amount"]} грн; '
            f'комісія: {transaction["commission"]} грн; '
            f'до отримання: {transaction["final_amount"]} грн'
        )

    print(f'Кількість транзакцій: {result["count"]}')
    print(f'Загальна сума після комісії: {result["total"]} грн')
