import os
import streamlit as st
import asyncio
from agent import SimpleShipmentAgent
import nest_asyncio
from utils import save_quotes_to_pdf, save_booking_confirmation_pdf
from agent import generate_tracking_number
import time
import json

nest_asyncio.apply()

st.title("Shipment Quote App")
st.header("Get a Shipment Quote")


if "agent" not in st.session_state:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    st.session_state.agent = SimpleShipmentAgent(
        api_key=GOOGLE_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        model="gemini-2.5-flash"
    )

source = st.text_input("Source City")
source_country = st.text_input("Source Country ")
source_postal = st.text_input("Source Postal Code")

destination = st.text_input("Destination City")
destination_country = st.text_input("Destination Country ")
destination_postal = st.text_input("Destination Postal Code")

weight = st.number_input("Weight (kg)", min_value=0.1)

st.subheader("Dimensions (cm)")
length = st.number_input("Length", min_value=1.0)
width = st.number_input("Width", min_value=1.0)
height = st.number_input("Height", min_value=1.0)

currency = st.selectbox(
    "Currency", ["USD", "EUR", "PKR", "AED", "INR"], index=None)

commodity = st.text_input("Commodity Type")

shipping_line = st.selectbox("Select Shipping Line", [
                             "DHL", "FedEx", "UPS"], index=None)

shipment_type = st.selectbox(
    "Shipment Type",
    ["Sea", "Air", "Land"],
    index=None,
    placeholder="Select one"
)

fragile = st.radio("Is the item fragile?", ["Yes", "No"], index=None)

if st.button("Get Quote", key="get_quote_btn"):

    shipment_details = {
        "origin": source,
        "origin_country": source_country,
        "origin_postal": source_postal,
        "destination": destination,
        "destination_country": destination_country,
        "destination_postal": destination_postal,
        "weight": weight,
        "length": length,
        "width": width,
        "height": height,
        "currency": currency,
        "commodity": commodity,
        "shipment_type": shipment_type,
        "fragile": fragile,
        "shipping_line": shipping_line,
    }
# Step 1: Get Quotes
    # Get rates and store in session
    rates = st.session_state.agent.get_quote(shipment_details)
    st.session_state.rates = rates
    st.session_state.shipment_details = shipment_details  

    st.subheader("Here are your quotes:")
    for r in rates:
        st.write(
            f"{r['service']} - {r['amount']} {shipment_details['currency']}")

    # Save Quotes PDF
    pdf_file = save_quotes_to_pdf(rates, shipment_details)
    with open(pdf_file, "rb") as f:
        st.download_button(
            "📥 Download Quotes PDF",
            f,
            file_name=pdf_file,
            key=f"download_quotes_pdf_{int(time.time())}"
        )

#  Step 2: Book Shipment
if "rates" in st.session_state:
    st.subheader("Book Your Shipment")

    final_line = st.selectbox(
        "Confirm/Change Shipping Line",
        ["DHL", "FedEx", "UPS"],
        index=None,
        key="confirm_line"
    )

    if st.button("Book Shipment", key="book_shipment_btn"):
        shipment_details = st.session_state.shipment_details
        selected_rate = next(
            (r for r in st.session_state.rates if final_line.lower()
             in r['service'].lower()),
            None
        )

        if selected_rate:
            tracking_number = generate_tracking_number()
            pdf_file = save_booking_confirmation_pdf(
                shipment_details, selected_rate,  tracking_number)
            st.success(
                f"✅ Shipment booked with {selected_rate['service']}.\n📦 Tracking Number: {tracking_number}")

            with open(pdf_file, "rb") as f:
                st.download_button(
                    "📥 Download Booking Confirmation PDF",
                    f,
                    file_name=pdf_file,
                    key=f"download_booking_pdf_{tracking_number}"
                )
        else:
            st.error("No matching rate found for the selected shipping line.")
