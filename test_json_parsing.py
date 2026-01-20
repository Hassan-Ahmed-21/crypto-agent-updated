import json

def test_json_parsing():
    analysis_raw = """{ "symbol": null, "intent": "metadata", "is_disallowed": false }

This user's input is about t..."""
    
    print(f"Testing with input: {analysis_raw!r}")
    
    try:
        start_idx = analysis_raw.find('{')
        end_idx = analysis_raw.rfind('}')
        
        if start_idx != -1 and end_idx != -1:
            json_str = analysis_raw[start_idx:end_idx+1]
            analysis = json.loads(json_str)
            print("Successfully parsed JSON:")
            print(json.dumps(analysis, indent=2))
        else:
            print("Could not find brace delimiters.")
            
    except Exception as e:
        print(f"Parsing failed: {e}")

if __name__ == "__main__":
    test_json_parsing()
