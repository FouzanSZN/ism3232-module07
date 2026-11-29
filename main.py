# main.py
# Author: Fouzan Haider

from agent import SupportChatbot
from database import (
    all_repairs,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools


def staff_review():
    """Let staff approve or reject waiting pickup-date requests."""
    requests = waiting_requests(DB_FILE)

    print("\n--- Staff Review ---")

    if not requests:
        print("There are no pending requests.")
        return

    for request in requests:
        print(
            f"\nRequest {request['number']}: "
            f"Repair {request['ticket_id']} → {request['new_value']}"
        )

        choice = input("Approve, reject, or skip? (a/r/s): ").strip().lower()

        if choice == "a":
            print(approve_request(DB_FILE, request["number"]))
        elif choice == "r":
            print(reject_request(DB_FILE, request["number"]))
        else:
            print("Request left waiting.")


def show_repairs():
    """Display all repair tickets and their current pickup dates."""
    print("\n--- Repair Records ---")

    for repair in all_repairs(DB_FILE):
        print(
            f"{repair['ticket_id']} | {repair['customer']} | "
            f"{repair['bike']} | {repair['status']} | "
            f"Pickup: {repair['pickup_date']}"
        )


def main():
    """Start the customer chat, then allow staff to review requests."""
    create_tables(DB_FILE)

    model = FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )

    bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        SpokewellTools(DB_FILE),
        model,
    )

    print("Welcome to Spokewell Bike Repair!")
    print("I'm Sunny. How can I help?")
    print("Type 'quit' to end the chat.\n")

    while True:
        message = input("You: ").strip()

        if message.lower() in ("quit", "exit"):
            break

        if message == "":
            continue

        print(f"Sunny: {bot.respond(message)}\n")

    staff_review()
    show_repairs()


if __name__ == "__main__":
    main()
