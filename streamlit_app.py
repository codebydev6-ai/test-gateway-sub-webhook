import streamlit as st
import requests
from pathlib import Path


API_URL = "http://127.0.0.1:8000"
PAYU_API = "https://subscriptiontest.citruspay.com/api/sub/v1/merchant/subscriptions"  # recurring API

# Path to static folder
css_file = Path("static/style.css")

# Load CSS file
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    st.warning("CSS file not found!")

st.title("testing subscription with PayU ")
plan = st.selectbox("Choose plan", ["Gold - ₹100/month", "Silver - ₹200/month", "Platinum - ₹500/month"])
email= st.text_input("enter your email", value="modiv2301@gmail.com")
firstname = st.text_input("enter your name", value="vivek modi")
phone = st.text_input("Enter your phone (optional)", value="9024555623")
amount = st.number_input("enter subscription amount", value=100)

if st.button("subscribe"):
    response = requests.post(f"{API_URL}/create-subscription", json={
        "plan": plan,
        "amount" :amount,
        "email" : email,
        "firstname" : firstname,
        "phone": phone,
    },)
    data = response.json()
    st.write("debug:" ,data)
    payu_url= data[PAYU_API ]
    params = data["params"]
    


    st.success("redirecting to payU sandbox........")
    st.markdown(f"[Click  here to pay]({payu_url}?{'&'.join([f'{k}={v}' for k,v in params.items()])})")
st.markdown("---")

if st.button("check status"):
        resp = requests.get(f"{API_URL}/subscription_db/users?email={email}")
        st.write("Subscription status:", resp.json())