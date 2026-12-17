class PaymentCardData:
    """Тестовые данные карты для mock-шлюза платежей Cinescope.

    Примечание: учебный mock-сервис оплаты Cinescope ожидает именно эти
    предопределённые реквизиты (включая expirationDate='12/25') для статуса SUCCESS.
    """

    VALID_CARD: dict[str, str | int] = {
        "cardNumber": "4242424242424242",
        "cardHolder": "Test User",
        "expirationDate": "12/25",
        "securityCode": 123,
    }
