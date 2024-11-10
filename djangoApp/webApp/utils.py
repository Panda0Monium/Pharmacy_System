from webApp.models import Transaction


def add_transaction(transaction_type,details):
    transaction = Transaction(
        transaction_type = transaction_type,
        details = details)
    transaction.save()