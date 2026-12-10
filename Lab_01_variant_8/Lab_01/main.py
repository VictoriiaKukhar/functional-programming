from app import render_report, run


def main() -> None:
    # Приклади банківських транзакцій для перевірки програми.
    transactions = [
        {
            "id": 1,
            "type": "переказ",
            "amount": 100,
            "currency": "USD",
            "status": "success",
        },
        {
            "id": 2,
            "type": "оплата",
            "amount": 50,
            "currency": "EUR",
            "status": "success",
        },
        {
            "id": 3,
            "type": "переказ",
            "amount": 200,
            "currency": "UAH",
            "status": "failed",
        },
        {
            "id": 4,
            "type": "покупка",
            "amount": 80,
            "currency": "UAH",
            "status": "success",
        },
    ]

    result = run(transactions)
    render_report(result)


if __name__ == "__main__":
    main()
