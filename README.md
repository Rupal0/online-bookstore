# BookNest — Online Bookstore

A resume-ready online bookstore built with Flask and SQLite. It lets visitors browse and search a catalogue, gives customers a secure account and shopping cart, records orders, and includes an administrator catalogue page.

## Features

- Search and category filters
- Customer registration, login, logout, and password hashing
- Persistent session cart with quantity controls
- Stock-aware checkout and order history
- Admin catalogue manager for adding and removing books
- Sample data added automatically on the first launch

## Run on Windows

1. Double-click `START_APP.bat`.
2. Wait for the first-time setup to complete.
3. Open `http://127.0.0.1:5000` in a browser.
4. Create an account and place a practice order.

To stop it, return to the command window and press `CTRL+C`.

## Make an admin account

After registering, open `bookstore.db` using a SQLite editor and change your account's `is_admin` value to `1`. For a portfolio demo, an interviewer can simply use the customer flow.

## Publish to GitHub

```powershell
cd C:\Users\Rupal\Documents\Codex\online-bookstore
git init
git add .
git commit -m "Build BookNest online bookstore"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/online-bookstore.git
git push -u origin main
```
