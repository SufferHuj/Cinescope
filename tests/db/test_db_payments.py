import allure

from enums import PaymentStatus


@allure.epic("Cinescope Database")
@allure.feature("Payments Table")
class TestDBPayments:
    def test_create_payment_success(self, db, payment_test_data):
        """Новый платёж получает ID."""
        payment = db.payments.create(payment_test_data)

        assert payment.id is not None

    def test_get_payment_by_id(self, db, payment_test_data):
        """Поиск платежа по ID."""
        created_payment = db.payments.create(payment_test_data)

        retrieved_payment = db.payments.get_by_id(created_payment.id)

        assert retrieved_payment is not None
        assert retrieved_payment.id == created_payment.id

    def test_create_payment_with_invalid_card_status(self, db, payment_test_data):
        """Сохранение статуса INVALID_CARD."""
        payment_test_data["status"] = PaymentStatus.INVALID_CARD
        created_payment = db.payments.create(payment_test_data)

        assert created_payment is not None
        assert created_payment.status == PaymentStatus.INVALID_CARD

    def test_create_payment_with_error_status(self, db, payment_test_data):
        """Сохранение статуса ERROR."""
        payment_test_data["status"] = PaymentStatus.ERROR
        created_payment = db.payments.create(payment_test_data)

        assert created_payment is not None
        assert created_payment.status == PaymentStatus.ERROR

    def test_delete_payment_success(self, db, payment_test_data):
        """Удалённый платёж больше не находится по ID."""
        payment = db.payments.create(payment_test_data)

        db.payments.delete(payment)

        retrieved_payment = db.payments.get_by_id(payment.id)
        assert retrieved_payment is None
