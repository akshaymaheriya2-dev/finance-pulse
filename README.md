FinancePulse: Personal Finance Analytics

FinancePulse is a smart financial tracking application designed to help individuals log transactions, monitor budgets, and gain interactive visual insights into their cash flows.

✨ Key Features

SQL Database Integration: Uses a professional relational database (SQLite via SQLAlchemy) instead of flat JSON files.

Secure Authentication: User-specific dashboards with password hashing.

Transaction Logger: Smooth input controls to log Expenses and Income.

Analytics Dashboard: Interactive category breakdown charts using Plotly.

Reporting: Export your financial data to CSV for end-of-month review.

🚀 Installation & Local Run

Clone or create the folder structure on your computer.

Install the required packages:

pip install -r requirements.txt


Initialize the SQL Database:

python database.py


Run the Streamlit application:

streamlit run app.py
