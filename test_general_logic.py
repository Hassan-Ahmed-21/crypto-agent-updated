import sys
import os
import json
from unittest.mock import MagicMock

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from src.processor import QueryProcessor

def test_general_intent():
    print("Testing General Intent Logic...")
    
    # 1. Initialize Processor with a mock LLM
    processor = QueryProcessor(kb_path="data/kb.json", api_key="test_key")
    
    # Mock the LLM client to return specific classification
    # First call: Classification -> General Knowledge
    # Second call: Answer Generation -> "Some answer"
    
    processor.llm.chat_completion = MagicMock(side_effect=[
        # Call 1: Intent Classification
        json.dumps({
            "symbol": None,
            "intent": "general_knowledge", 
            "is_disallowed": False
        }),
        # Call 2: Final Answer Generation
        "Cryptocurrencies come in many types..."
    ])
    
    query = "Tell me about types of crypto"
    response, confidence = processor.process_query(query)
    
    print(f"Query: {query}")
    print(f"Response: {response}")
    print(f"Confidence: {confidence}")
    
    if "Source: General Knowledge" in response:
        print("SUCCESS: Correctly identified source as General Knowledge")
    else:
        print("FAILURE: Did not use General Knowledge source")

if __name__ == "__main__":
    test_general_intent()
