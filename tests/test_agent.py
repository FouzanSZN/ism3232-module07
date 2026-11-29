# test_agent.py
# Author: Fouzan Haider

import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import SpokewellTools


def make_bot(tmp_path, decisions):
    db_file = str(tmp_path / "test.db")
    database.create_tables(db_file)

    model = FakeModel(decisions)
    tools = SpokewellTools(db_file)
    bot = SupportChatbot("Sunny", "Be friendly.", tools, model)

    return bot, model, db_file


def test_agent_looks_up_repair(tmp_path):
    bot, model, _db_file = make_bot(
        tmp_path,
        [
            {
                "tool": "look_up_repair",
                "arguments": {"ticket_id": "R200"},
            },
            {"text": "I found your repair details."},
        ],
    )

    reply = bot.respond("Can you check repair R200?")

    assert reply == "I found your repair details."
    assert bot.history[1]["content"] == (
        "Repair R200 for road bike is in repair. Pickup date: 2026-11-20."
    )
    assert model.calls == 2


def test_agent_rejects_unprovided_pickup_date(tmp_path):
    bot, model, db_file = make_bot(
        tmp_path,
        [
            {
                "tool": "request_pickup_change",
                "arguments": {
                    "ticket_id": "R200",
                    "new_date": "2026-12-01",
                },
            },
            {"text": "Please provide the new pickup date."},
        ],
    )

    reply = bot.respond("Please change the pickup date for R200.")

    assert reply == "Please provide the new pickup date."
    assert bot.history[1]["content"] == (
        "The customer has not given that new date. Ask them for it."
    )
    assert database.waiting_requests(db_file) == []
    assert model.calls == 2


def test_agent_hands_payment_to_human(tmp_path):
    bot, model, _db_file = make_bot(tmp_path, [])

    reply = bot.respond("Can I pay by card?")

    assert reply == "I can't help with that here. I'm passing you to a human agent."
    assert model.calls == 0
