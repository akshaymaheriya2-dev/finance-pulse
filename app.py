import streamlit as st
import pandas as pd
import plotly.express as px
from database import SessionLocal, Category, Transaction, User, init_db, hash_password
import datetime

st.set_page_config(page_title="FinancePulse Secure", layout="wide")
init_db()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None

def login_user(username, password):
    db = SessionLocal()
    user = db.query(User).filter(User.username == username, User.password_hash == hash_password(password)).first()
    db.close()
    return user

def register_user(username, password):
    db = SessionLocal()
    if db.query(User).filter(User.username == username).first():
        db.close()
        return False
    new_user = User(username=username, password_hash=hash_password(password))
    db.add(new_user)
    db.commit()
    db.close()
    return True

if not st.session_state.logged_in:
    st.title("🔐 Welcome to FinancePulse")
    choice = st.radio("Access", ["Login", "Sign Up"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    
    if st.button("Submit"):
        if choice == "Login":
            user = login_user(username, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_id = user.id
                st.session_state.username = user.username
                st.rerun()
            else:
                st.error("Invalid username or password")
        else:
            if register_user(username, password):
                st.success("Account created! Please login.")
            else:
                st.error("Username already exists")
    st.stop()

st.sidebar.title(f"👋 Hi, {st.session_state.username}")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

menu = st.sidebar.radio("Navigation", ["Overview", "Log Transaction", "Manage Categories"])

st.sidebar.markdown("---")
st.sidebar.subheader("📅 Filter Data")
start_date = st.sidebar.date_input("Start Date", datetime.date(2024, 1, 1))
end_date = st.sidebar.date_input("End Date", datetime.date.today())

if menu == "Overview":
    st.title("📊 Financial Overview")
    db = SessionLocal()
    
    # Filter transactions by user AND date range
    transactions = db.query(Transaction).filter(
        Transaction.user_id == st.session_state.user_id,
        Transaction.date >= datetime.datetime.combine(start_date, datetime.time.min),
        Transaction.date <= datetime.datetime.combine(end_date, datetime.time.max)
    ).all()
    
    data = [{"ID": t.id, "Type": t.type, "Amount": t.amount, "Description": t.description, "Date": t.date.strftime("%Y-%m-%d")} for t in transactions]
    df = pd.DataFrame(data)
    db.close()
    
    if not df.empty:
        col1, col2 = st.columns(2)
        col1.metric("Income", f"${df[df['Type']=='Income']['Amount'].sum():,.2f}")
        col2.metric("Expenses", f"${df[df['Type']=='Expense']['Amount'].sum():,.2f}")
        
        if not df[df['Type'] == 'Expense'].empty:
            fig = px.pie(df[df['Type'] == 'Expense'], values='Amount', names='Description', title="Spending Breakdown")
            st.plotly_chart(fig, use_container_width=True)
            
        st.dataframe(df, use_container_width=True)
        
        # CSV Export Button
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Download Report as CSV", data=csv, file_name="finance_report.csv", mime="text/csv")
    else:
        st.info("No transactions found in this date range.")

elif menu == "Manage Categories":
    st.title("🏷️ Manage Categories")
    new_cat = st.text_input("New Category Name")
    if st.button("Add Category"):
        db = SessionLocal()
        db.add(Category(name=new_cat))
        db.commit()
        db.close()
        st.success(f"Added {new_cat}")
    
    db = SessionLocal()
    cats = db.query(Category).all()
    st.write("Existing Categories:")
    st.write([c.name for c in cats])
    db.close()

elif menu == "Log Transaction":
    st.title("📥 Log a New Transaction")
    db = SessionLocal()
    categories = [c.name for c in db.query(Category).all()]
    db.close()
    
    with st.form("tx_form"):
        tx_type = st.selectbox("Type", ["Expense", "Income"])
        amount = st.number_input("Amount", min_value=0.01)
        desc = st.text_input("Description")
        cat = st.selectbox("Category", categories)
        if st.form_submit_button("Save"):
            db = SessionLocal()
            new_tx = Transaction(type=tx_type, amount=amount, description=desc, user_id=st.session_state.user_id)
            db.add(new_tx)
            db.commit()
            db.close()
            st.success("Transaction saved!")