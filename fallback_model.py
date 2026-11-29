# fallback_model.py
# Author: Fouzan Haider


class FallbackModel:
    """Try the primary model first, then use a backup if it fails."""

    def __init__(self, primary_model, fallback_model):
        self.primary_model = primary_model
        self.fallback_model = fallback_model

    def decide(self, instructions, history, tools):
        """Use the fallback model when the primary model returns no decision."""
        decision = self.primary_model.decide(instructions, history, tools)

        if decision is None:
            return self.fallback_model.decide(instructions, history, tools)

        return decision
