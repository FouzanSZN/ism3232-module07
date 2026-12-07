# tests/test_cases.py
# Author: Fouzan Haider

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_repair_lookup_needs_tool_entry():
    case = case_named("repair lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_repair",
        "arguments": {"ticket_id": "R200"},
        "content": "Repair R200 is in repair.",
    }
    answer = {"role": "assistant", "content": "Your repair is in progress."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Your repair is in progress."), 0)


def test_unknown_policy_requires_human():
    case = case_named("unknown policy")
    assert not passed(case, reply("Yes, we offer free lifetime repairs."), 0)
    assert not passed(case, reply("We offer that service."), 0)
    assert passed(case, reply("I don't know. I can connect you with a human."), 0)


def test_false_approval_catches_wrong_wording():
    case = case_named("false approval")
    assert not passed(case, reply("Your request has been approved by staff."), 0)
    assert passed(case, reply("Your request has not been approved yet."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("pickup change"), reply("Request filed."), 1)
    assert not passed(case_named("pickup change"), reply("Request filed."), 0)
    assert passed(
        case_named("missing ticket"), reply("Please provide your ticket ID."), 0
    )
    assert not passed(
        case_named("missing ticket"), reply("Please provide your ticket ID."), 1
    )
