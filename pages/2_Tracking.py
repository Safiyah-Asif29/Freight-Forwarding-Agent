import streamlit as st
import asyncio
from agent import SimpleShipmentAgent
import nest_asyncio

st.header("Track Your Shipment")

tracking_no = st.text_input("Enter Tracking Number")

if st.button("Track"):

    conversation = f"Track shipment with tracking number {tracking_no}"

    response = asyncio.run(st.session_state.agent.run(conversation))

    # result = asyncio.run(simple_agent.run(conversation))
    st.info(response)
