import streamlit as st

from agent import SupportChatbot
from database import (
    all_repairs,
    approve_request,
    create_tables,
    find_part,
    part_names,
    reject_request,
    repairs_by_status,
    set_part_stock,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools


def make_model(choice):
    """Choose the AI model with fallback or keyword-only mode."""
    if choice == "Ollama + keyword fallback":
        return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())
    return KeywordModel()


st.set_page_config(page_title="Spokewell Bike Repair")
create_tables(DB_FILE)

st.title("Spokewell Bike Repair")

choice = st.sidebar.radio(
    "Assistant model",
    ["Ollama + keyword fallback", "Keyword only"],
)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        SpokewellTools(DB_FILE),
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    st.subheader("Chat with Sunny")
    st.caption("Ask Sunny about a repair, a part, or a pickup change")

    for message in bot.history:
        if message["role"] == "tool":
            continue

        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can we help?")

    if prompt:
        with st.spinner("Sunny is thinking..."):
            bot.respond(prompt)
        st.rerun()

with staff_tab:
    st.subheader("Staff Dashboard")

    if "staff_notice" in st.session_state:
        st.info(st.session_state.staff_notice)
        del st.session_state.staff_notice

    st.markdown("### Waiting for approval")
    requests = waiting_requests(DB_FILE)

    if not requests:
        st.write("There are no pending requests.")
    else:
        for request in requests:
            st.text(
                f"Request {request['number']} | "
                f"Repair {request['ticket_id']} | "
                f"Requested pickup: {request['new_value']}"
            )

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Approve",
                    key=f"approve_{request['number']}",
                ):
                    result = approve_request(DB_FILE, request["number"])
                    st.session_state.staff_notice = result
                    st.rerun()

            with col2:
                if st.button(
                    "Reject",
                    key=f"reject_{request['number']}",
                ):
                    result = reject_request(DB_FILE, request["number"])
                    st.session_state.staff_notice = result
                    st.rerun()

    st.markdown("### All repair records")
    st.dataframe(all_repairs(DB_FILE), use_container_width=True)

    st.markdown("### Repairs by status")
    st.dataframe(repairs_by_status(DB_FILE), use_container_width=True)

    st.markdown("### Restock a part")

    names = part_names(DB_FILE)

    if names:
        with st.form("restock_form"):
            selected_part = st.selectbox("Part", names)
            current_part = find_part(DB_FILE, selected_part)

            stock = st.number_input(
                "New stock quantity",
                min_value=0,
                value=int(current_part["stock"]),
                step=1,
            )

            submitted = st.form_submit_button("Update stock")

            if submitted:
                set_part_stock(DB_FILE, selected_part, int(stock))
                st.session_state.staff_notice = (
                    f"{selected_part} stock updated to {int(stock)}."
                )
                st.rerun()
