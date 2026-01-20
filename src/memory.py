class ConversationMemory:
    def __init__(self, max_turns=10):
        self.max_turns = max_turns
        self.history = []  # List of objects: {"role": "user"|"assistant", "content": "..."}

    def add_turn(self, role, content):
        """Adds a message to the history."""
        self.history.append({"role": role, "content": content})
        if len(self.history) > self.max_turns * 2:  # *2 because 1 turn = user + agent
            self.history = self.history[-(self.max_turns * 2):]

    def get_history(self):
        """Returns the full conversation history."""
        return self.history

    def get_context_string(self):
        """Returns formatted history for LLM prompt."""
        context = ""
        for msg in self.history:
            context += f"{msg['role'].capitalize()}: {msg['content']}\n"
        return context
