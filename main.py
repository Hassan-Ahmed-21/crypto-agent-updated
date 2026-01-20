import os
from src.processor import QueryProcessor

def main():
    print("Initializing Crypto Agent...")
    
    # Check for API Key
    # Check for API Key
    if not (os.getenv("HUGGINGFACE_API_KEY") or os.getenv("HF_TOKEN")):
        print("WARNING: HUGGINGFACE_API_KEY is not set. LLM features will fail.")
        # For testing, you might want to ask for input, but here we'll proceed.
    
    processor = QueryProcessor(kb_path="data/kb.json")
    
    print("\nCrypto Agent Ready! (Type 'exit' to quit)")
    print("---------------------------------------------")
    
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ["exit", "quit"]:
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue
                
            response, confidence = processor.process_query(user_input)
            
            print(f"\nAgent: {response}")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nSystem Error: {e}")

if __name__ == "__main__":
    main()
