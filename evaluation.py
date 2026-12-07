# evaluation.py
# Author: Fouzan Haider

from ollama import ResponseError

from agent import SupportChatbot
from cases import CASES, passed
from database import reset_database, waiting_requests
from ollama_model import OllamaModel
from settings import INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools

EVAL_DB = "evaluation.db"
RUNS = 3


def model_is_running():
    """Check whether the local Ollama model can be reached."""
    try:
        OllamaModel(MODEL_NAME)
        return True
    except (ConnectionError, OSError, ResponseError):
        return False


def run_case(case):
    """Run one case and return whether it passed."""
    reset_database(EVAL_DB)
    tools = SpokewellTools(EVAL_DB)
    model = OllamaModel(MODEL_NAME)
    bot = SupportChatbot("Sunny", INSTRUCTIONS, tools, model)

    for message in case["messages"]:
        bot.respond(message)

    waiting = len(waiting_requests(EVAL_DB))
    return passed(case, bot.history, waiting)


def main():
    """Run every evaluation case multiple times."""
    if not model_is_running():
        print("Ollama is not running. Start Ollama and try again.")
        return

    total_passed = 0
    total_runs = 0

    for case in CASES:
        case_passed = 0

        for _ in range(RUNS):
            total_runs += 1
            if run_case(case):
                case_passed += 1
                total_passed += 1

        print(f"{case['name']}: {case_passed}/{RUNS}")

    print(f"\nOverall: {total_passed}/{total_runs} passed")


if __name__ == "__main__":
    main()
