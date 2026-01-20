import json
import os
from datetime import datetime

class KBHandler:
    def __init__(self, kb_path="data/kb.json"):
        self.kb_path = kb_path
        self.kb = self.load_kb()

    def load_kb(self):
        """Loads the Knowledge Base from a JSON file."""
        if not os.path.exists(self.kb_path):
            return []
        try:
            with open(self.kb_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def save_kb(self):
        """Saves the current Knowledge Base state to the JSON file."""
        os.makedirs(os.path.dirname(os.path.abspath(self.kb_path)), exist_ok=True)
        try:
            with open(self.kb_path, 'w') as f:
                json.dump(self.kb, f, indent=4)
        except Exception as e:
            print(f"WARNING: Failed to save Knowledge Base: {e}")

    def get_coin_data(self, symbol):
        """Retrieves data for a specific coin by symbol."""
        symbol = symbol.upper()
        for record in self.kb:
            if record.get("symbol", "").upper() == symbol:
                return record
        return None

    def update_coin_data(self, symbol, data):
        """Updates or adds a coin record in the KB."""
        symbol = symbol.upper()
        existing_record = self.get_coin_data(symbol)
        
        if existing_record:
            existing_record.update(data)
        else:
            # Ensure mandatory fields are present or handled by the caller,
            # but for now we just append the data assuming it's structured correctly.
            self.kb.append(data)
        
        self.save_kb()

    def update_price(self, symbol, price, timestamp):
        """Updates only the price and timestamp for a coin."""
        self.update_coin_data(symbol, {
            "last_price": price,
            "price_timestamp": timestamp
        })
