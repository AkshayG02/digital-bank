from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
import random
import string


def generate_account_number():
    return ''.join(random.choices(string.digits, k=10))

class BankAccount(models.Model):
    ACCOUNT_TYPES = (
        ('Savings', 'Savings'),
        ('Current', 'Current'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='bank_account')
    account_number = models.CharField(max_length=10, unique=True, default=generate_account_number)
    account_type = models.CharField(max_length=10, choices=ACCOUNT_TYPES, default='Savings')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.account_number}"

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('Deposit', 'Deposit'),
        ('Withdrawal', 'Withdrawal'),
        ('Transfer', 'Transfer'),
    )
   
    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after_transaction = models.DecimalField(max_digits=12, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=255, blank=True)

    
    receiver_account = models.ForeignKey(BankAccount, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_transactions')

    def __str__(self):
        return f"{self.transaction_type} of ₹{self.amount} on {self.account.account_number}"
    
    
    
