from django.contrib import admin
from .models import Transaction, BankAccount
# Register your models here.
admin.site.register(Transaction)
admin.site.register(BankAccount)
