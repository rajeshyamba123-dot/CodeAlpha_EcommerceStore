# CodeAlpha - Simple E-commerce Store

A beginner-friendly Django + MySQL e-commerce project with product listing, product details, session-based cart, registration/login, checkout/order creation, and Django admin product management.

## Requirements
- Python 3.10+
- MySQL Server running locally
- VS Code

## 1. Create the database
Open MySQL command line or MySQL Workbench and run:

```sql
CREATE DATABASE ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

The project settings currently use:
- MySQL username: `root`
- MySQL password: `root`
- Host: `127.0.0.1`
- Port: `3306`
- Database: `ecommerce_db`

If your actual MySQL password is different, change `PASSWORD` in `ecommerce/settings.py`.

## 2. Open the folder in VS Code
Extract the ZIP, then open the `CodeAlpha_EcommerceStore` folder in VS Code.

Open Terminal in VS Code and run:

### Windows
```powershell
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
```

If `mysqlclient` installation fails on Windows, install the MySQL development/build prerequisites or use a compatible Python version and retry. Do not change to SQLite unless your internship allows it.

## 3. Create tables
```powershell
py manage.py makemigrations shop
py manage.py migrate
```

## 4. Create admin login
```powershell
py manage.py createsuperuser
```
Enter a username, email (optional), and password when asked.

## 5. Start the website
```powershell
py manage.py runserver
```

Open:
- Store: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## 6. Add products
Sign in at `/admin/` using your superuser account. Open **Products** and add products with:
- Name
- Description
- Price
- Image URL (optional; use a direct image URL)
- Stock

The products will appear on the home page.

## 7. Test the project
1. Register a normal user account.
2. Open a product and add it to cart.
3. Change quantity or remove it in the cart.
4. Click checkout and enter delivery details.
5. Place the order.
6. Open **My orders** to see the order.
7. Admin can view and update order status.

## Notes
- Checkout is a demo order flow. It does not collect payment or connect to a payment gateway.
- Cart contents are stored in the user's Django session.
- This is a learning project. Before public deployment, set `DEBUG=False`, use a strong secret key, configure allowed hosts, HTTPS, secure cookies, and environment variables for database credentials.
