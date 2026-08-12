@echo off
echo Setting up the Online Bookstore...
python -m venv venv
call venv\Scripts\activate

echo Upgrading pip and build tools to avoid C++ errors...
python -m pip install --upgrade pip setuptools wheel

echo Installing dependencies...
pip install -r requirements.txt

echo Starting the app...
python app.py
pause