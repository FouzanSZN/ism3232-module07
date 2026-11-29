import database
from tools import SpokewellTools


def make_tools(tmp_path):
    """Build tools over a fresh database with sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SpokewellTools(db_file)


def customer(text):
    """Build a history containing one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_ticket_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "R200"},
        customer("Where is my repair ticket R200?"),
    )
    assert "Repair R200" in reply
    assert "in repair" in reply


def test_pickup_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_pickup_change",
        {"ticket_id": "R200", "new_date": "2026-12-01"},
        customer("Please change R200 pickup to 2026-12-01"),
    )
    assert "Request 1" in reply
    assert "has not changed yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("Hello"))
    assert "There is no tool named" in reply


def test_missing_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_repair", {}, customer("Where is my bike?"))
    assert "ticket ID is missing" in reply


def test_made_up_ticket_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_repair",
        {"ticket_id": "R201"},
        customer("Where is my repair R200?"),
    )
    assert "has not given that ticket ID" in reply


def test_part_lookup_checks_customer_named_part(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "check_part",
        {"item": "brake pads"},
        customer("Do you have brake pads?"),
    )
    assert "0 of the brake pads" in reply
