# python-secure-inventory-management-project
This is an inventory management system built in python using a SQLite database to keep a users, orders, and inventory table. Users sign into accounts, make or review orders, and replenish inventory. Please refer to the README for an update on the roadmap.

## Features

- Create customer accounts and authenticate users
- Store passwords using salted PBKDF2-HMAC-SHA-256 hashes
- Check apple inventory
- Purchase apples with quantity validation
- Automatically add inventory when stock is insufficient
- Log orders in SQLite
- Use parameterized SQL queries to reduce SQL injection risk

## Security Features

- Passwords are not stored in plaintext
- Each password receives a unique random salt
- Password hashes are compared with `hmac.compare_digest()`
- SQLite queries use parameterized statements
- User input is validated for required fields and positive quantities

## Requirements

- Python 3.x
- No external packages required

## Run

```bash
python main.py
```

## Demo Flow

1. Start the application.
2. Attempt to log in or select the signup option after an unsuccessful login.
3. Create an account.
4. Log in with the new account.
5. Check stock, buy apples, or view order history.

## MVP Limitations

- The SQLite database runs in memory, so data resets when the program exits.
- Inventory currently contains one product: apples.
- Login limiting applies only during the current program session.
- Order history is currently a shared activity log rather than user-specific.

## Future Improvements

- Persist SQLite data for more impactful order and login metadata
- Add user-specific order history and admin roles
- Add item prices and purchase totals
- Add persistent account lockout/rate limiting

## Author

Hamzah
