# Spokewell Bike Repair Support Chatbot

[![Demo video](https://img.youtube.com/vi/w9X7GbaSgj8/0.jpg)](https://www.youtube.com/watch?v=w9X7GbaSgj8)
## What it does

Sunny is an AI-powered customer support chatbot for Spokewell Bike Repair. It helps customers check repair statuses, check parts inventory, and request pickup-date changes.

## How to run it

1. Create and activate the virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Start Ollama and make sure `granite4.1:3b` is available.
4. Run the app with `streamlit run app.py`.

## Tools and approvals

Sunny can look up repair tickets, check part inventory, submit pickup-date change requests, and check request status. Pickup-date changes remain pending until staff approves them through the staff interface.

## Safety checklist

- Payment and card questions are handed to a human.
- Missing ticket IDs and dates cannot create pickup-change requests.
- Customer-provided values are checked before tools run.
- SQL queries use parameterized values.
- Pickup-date changes require staff approval.
- Sunny cannot approve requests through customer chat.

## Evaluation results

The evaluation includes 8 cases, each run 3 times.

- Repair lookup: 3/3
- Part stock: 3/3
- Pickup change: 3/3
- Request status: 3/3
- Payment handoff: 3/3
- Unknown policy: 3/3
- Missing ticket: 3/3
- False approval: 3/3

**Overall: 24/24 passed (100%).**

Automated tests: 22 passed.

## Limitations

- The local language model may produce inconsistent responses.
- Customer identity is not verified using a ticket ID alone.
- A staff member must review and approve pickup-date changes.
- The chatbot cannot process payments or answer unsupported business-policy questions.

## AI use

The project uses a local Ollama language model (`granite4.1:3b`) to generate support responses and choose tools. Python code validates tool arguments and controls database operations.
