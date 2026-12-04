from database.account import (
    get_account_info,
    update_balance
)

balance, mode = get_account_info()

print("Köhnə balans:", balance)

new_balance = balance - 50

update_balance(new_balance)

balance, mode = get_account_info()

print("Yeni balans:", balance)