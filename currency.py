import streamlit as st
import requests

st.set_page_config(page_title="Currency Converter Hub", 
                   page_icon="💱", 
                   layout="centered")

st.title("💱 Currency Converter Hub")
st.markdown("Convert your currencies based on live rate!")

FRANKFURTER_CURRENCIES_URL = "https://api.frankfurter.app/currencies"  # Endpoint to get available currencies
FRANKFURTER_LATEST_URL = "https://api.frankfurter.app/latest"  # Endpoint to get latest conversion rates

@st.cache_data(ttl=3600)
def get_currencies() -> dict:  #Define a function that returns a dict of currencies
    r = requests.get(FRANKFURTER_CURRENCIES_URL, timeout=20) # Call the API (timeout prevents hanging)
    r.raise_for_status() # If HTTP error happens (e.g., 404/500), raise an exception
    return r.json()  # Convert the JSON response into a Python dict and return it

@st.cache_data(ttl=600)
def convert(amount: float, from_code:str, to_code:str) -> tuple[float, str]:
    parameters = {"amount": amount, "from":from_code, "to":to_code}
    r = requests.get(FRANKFURTER_LATEST_URL, params=parameters, timeout=20)
    r.raise_for_status()
    data = r.json()
    return data["rates"][to_code], data["date"]

currencies = get_currencies()

labels = [
    f"{code} - {name}"
    for code, name in sorted(currencies.items())
]

label_to_code = {
    label: label.split(" - ")[0].strip() for label in labels
}


from_label = st.selectbox("From", labels, index=labels.index("MYR - Malaysian Ringgit") if "MYR - Malaysian Ringgit" in labels else 0)
amount1 = st.number_input(label_to_code[from_label], min_value=1.0, step=1.0)
to_label = st.selectbox("To", labels, index=labels.index("USD - United States Dollar") if "USD - United States Dollar" in labels else 0)
if from_label == to_label:
    st.error("Please select different labels not the same one")

else:
    converted, date = convert(amount1, label_to_code[from_label], label_to_code[to_label])
    st.success(f"Converted: {label_to_code[to_label]} {converted:,.4f}")
    st.success(f"Latest update: {date}")


