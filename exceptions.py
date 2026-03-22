class HandoffRequired(Exception):
    """Raised by tools to signal the API that user input is needed."""

    def __init__(self, question: str):
        self.question = question
        super().__init__(question)
