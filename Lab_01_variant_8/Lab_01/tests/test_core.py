from copy import deepcopy

from core import make_transaction_processor


def sample_transactions():
    return [
        {
            "id": 1,
            "type": "переказ",
            "amount": 10.0,
            "currency": "USD",
            "status": "success",
        },
        {
            "id": 2,
            "type": "оплата",
            "amount": 50.0,
            "currency": "UAH",
            "status": "failed",
        },
        {
            "id": 3,
            "type": "покупка",
            "amount": 200.0,
            "currency": "UAH",
            "status": "success",
        },
    ]


def create_processor():
    return make_transaction_processor(
        get_rate=lambda currency: {"USD": 40.0, "UAH": 1.0}[currency],
        commission_fn=lambda amount: amount * 0.01,
        accept=lambda amount: amount >= 100,
    )


def test_correct_calculation():
    result = create_processor()(sample_transactions())

    assert result["count"] == 2
    assert result["total"] == 594.0
    assert result["transactions"][0]["converted_amount"] == 400.0
    assert result["transactions"][0]["commission"] == 4.0
    assert result["transactions"][0]["final_amount"] == 396.0


def test_referential_transparency():
    transactions = sample_transactions()
    processor = create_processor()

    first_result = processor(transactions)
    second_result = processor(transactions)

    assert first_result == second_result


def test_no_mutation():
    transactions = sample_transactions()
    original = deepcopy(transactions)

    create_processor()(transactions)

    assert transactions == original


def test_only_successful_and_minimum_amount_transactions():
    result = create_processor()(sample_transactions())

    ids = [item["id"] for item in result["transactions"]]
    assert ids == [1, 3]
