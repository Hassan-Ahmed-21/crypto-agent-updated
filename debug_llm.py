import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
sys.path.append(os.path.abspath("."))

from src.processor import QueryProcessor

# Mock API Key if needed or rely on env
# os.environ["HUGGINGFACE_API_KEY"] = "..." 

def test_query():
    print("Initializing Processor...")
    try:
        processor = QueryProcessor(kb_path="data/kb.json")
        query = "what do you know about crypto"
        print(f"Processing query: '{query}'")
        response, confidence = processor.process_query(query)
        print(f"Response: {response}")
        print(f"Confidence: {confidence}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_query()
