from django.contrib import admin
from webApp.models import Transaction, TransactionType


def add_transaction(transaction_type,details):
    transaction = Transaction(
        transaction_type = transaction_type,
        details = details)
    transaction.save()