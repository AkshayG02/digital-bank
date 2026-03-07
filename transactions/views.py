from django.shortcuts import render, redirect
from .models import BankAccount, Transaction
from django.contrib.auth.decorators import login_required
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.db import transaction 
# Create your views here.


@login_required(login_url='/accounts/login/')
def dashboard_view(request):
    account = BankAccount.objects.get(user=request.user)
    
    # Fetch the last 5 transactions for this specific account, ordered by newest first
    recent_transactions = Transaction.objects.filter(account=account).order_by('-timestamp')[:5]
    
    context = {
        'account': account,
        'transactions': recent_transactions
    }
    return render(request, 'transactions/dashboard.html', context)




@login_required(login_url='/accounts/login/')
def deposit_view(request):
    account = BankAccount.objects.get(user=request.user)

    if request.method == 'POST':
        amount_str = request.POST.get('amount')
        
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                messages.error(request, "Deposit amount must be greater than zero.")
            else:
                with transaction.atomic():
                    # 1. Add money to the balance
                    account.balance += amount
                    account.save()
                    
                    # 2. Create the permanent transaction record
                    Transaction.objects.create(
                        account=account,
                        transaction_type='Deposit',
                        amount=amount,
                        balance_after_transaction=account.balance,
                        description="Cash Deposit"
                    )
                    
                messages.success(request, f"Successfully deposited ₹{amount}. New balance is ₹{account.balance}.")
                return redirect('dashboard')
                
        except (InvalidOperation, TypeError):
            messages.error(request, "Please enter a valid amount.")

    return render(request, 'transactions/deposit.html', {'account': account})


@login_required(login_url='/accounts/login/')
def withdraw_view(request):
    account = BankAccount.objects.get(user=request.user)

    if request.method == 'POST':
        amount_str = request.POST.get('amount')
        
        try:
            amount = Decimal(amount_str)
            
            if amount <= 0:
                messages.error(request, "Withdrawal amount must be greater than zero.")
                
            
            elif amount > account.balance:
                messages.error(request, f"Insufficient funds. Your current balance is only ₹{account.balance}.")
                
            else:
                with transaction.atomic():
                    # 1. Deduct money from the balance
                    account.balance -= amount
                    account.save()
                    
                    # 2. Create the permanent transaction record
                    Transaction.objects.create(
                        account=account,
                        transaction_type='Withdrawal', 
                        amount=amount,
                        balance_after_transaction=account.balance,
                        description="Cash Withdrawal"
                    )
                    
                messages.success(request, f"Successfully withdrew ₹{amount}. Remaining balance is ₹{account.balance}.")
                return redirect('dashboard')
                
        except (InvalidOperation, TypeError):
            messages.error(request, "Please enter a valid amount.")

    return render(request, 'transactions/withdraw.html', {'account': account})



@login_required(login_url='/accounts/login/')
def transfer_view(request):
    sender_account = BankAccount.objects.get(user=request.user)

    if request.method == 'POST':
        receiver_account_number = request.POST.get('account_number')
        amount_str = request.POST.get('amount')
        
        try:
            amount = Decimal(amount_str)
            
            # Validation 1: Check for zero or negative amount
            if amount <= 0:
                messages.error(request, "Transfer amount must be greater than zero.")
                
            # Validation 2: Check for insufficient funds
            elif amount > sender_account.balance:
                messages.error(request, f"Insufficient funds. Your balance is ₹{sender_account.balance}.")
                
            # Validation 3: Prevent transferring to yourself
            elif receiver_account_number == sender_account.account_number:
                messages.error(request, "You cannot transfer money to your own account.")
                
            else:
                try:
                    # Validation 4: Check if the receiving account actually exists
                    receiver_account = BankAccount.objects.get(account_number=receiver_account_number)
                    
                    # The Atomic Block: Everything inside here happens together, or fails together
                    with transaction.atomic():
                        
                        # 1. Deduct from Sender
                        sender_account.balance -= amount
                        sender_account.save()
                        
                        # 2. Add to Receiver
                        receiver_account.balance += amount
                        receiver_account.save()
                        
                        # 3. Create Sender's Ledger Record (Money Out)
                        Transaction.objects.create(
                            account=sender_account,
                            transaction_type='Transfer',
                            amount=amount,
                            balance_after_transaction=sender_account.balance,
                            description=f"Transfer to {receiver_account.user.username}",
                            receiver_account=receiver_account
                        )
                        
                        # 4. Create Receiver's Ledger Record (Money In)
                        Transaction.objects.create(
                            account=receiver_account,
                            transaction_type='Deposit',
                            amount=amount,
                            balance_after_transaction=receiver_account.balance,
                            description=f"Received transfer from {sender_account.user.username}"
                        )
                        
                    messages.success(request, f"Successfully transferred ₹{amount} to {receiver_account.user.username}.")
                    return redirect('dashboard')
                    
                except BankAccount.DoesNotExist:
                    messages.error(request, "The account number you entered does not exist.")
                    
        except (InvalidOperation, TypeError):
            messages.error(request, "Please enter a valid amount.")

    return render(request, 'transactions/transfer.html', {'account': sender_account})


                    
                        
                        
                        
                        
                        
                        