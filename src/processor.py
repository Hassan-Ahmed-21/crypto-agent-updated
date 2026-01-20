import datetime
import json
from .kb_handler import KBHandler
from .api_handler import CryptoAPIHandler
from .memory import ConversationMemory
from .llm_client import LLMClient

class QueryProcessor:
    def __init__(self, kb_path="data/kb.json", api_key=None):
        self.kb = KBHandler(kb_path)
        self.api = CryptoAPIHandler()
        self.memory = ConversationMemory()
        self.llm = LLMClient(api_key)

    def process_query(self, user_input):
        """
        Main pipeline:
        1. Parse Intent/Entity
        2. Resolve Context
        3. Check KB -> Check API
        4. Generate Answer / Reject
        """
        # 1. Contextual Resolution & Intent Detection
        # We ask LLM to extract entity and intent, considering history
        history_str = self.memory.get_context_string()
        
        system_prompt = """
        You are a Crypto Assistant. Analyze the user's input and conversation history.
        Identify the target 'coin' (symbol) and the 'intent'.
        If the user refers to 'it', 'the coin', etc., use history to resolve the symbol.
        
        Output JSON ONLY:
        {
          "symbol": "BTC" or null,
          "intent": "price" | "metadata" | "general_knowledge" | "disallowed",
          "is_disallowed": boolean
        }
        
        Disallowed topics: Price prediction, investment advice, hypothetical questions.
        Allowed: Current price, market cap, facts, history, consensus, general crypto concepts.
        If the question is about crypto in general (e.g., "what is mining?", "types of crypto"), set symbol to null and intent to "general_knowledge".
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"History:\n{history_str}\nUser Input: {user_input}"}
        ]
        
        analysis_raw = self.llm.chat_completion(messages)
        
        # Check if LLM returned a direct error message
        if analysis_raw.startswith("Error") or analysis_raw.startswith("LLM Error"):
             print(f"DEBUG: LLM returned error: {analysis_raw}")
             return f"System Error: {analysis_raw}", 0.0

        try:
            # Robust JSON extraction: look for first { and last }
            start_idx = analysis_raw.find('{')
            end_idx = analysis_raw.rfind('}')
            
            if start_idx != -1 and end_idx != -1:
                json_str = analysis_raw[start_idx:end_idx+1]
                analysis = json.loads(json_str)
            else:
                # Fallback to existing logic if no brackets found (unlikely for valid JSON)
                if "```json" in analysis_raw:
                    analysis_raw = analysis_raw.split("```json")[1].split("```")[0]
                elif "```" in analysis_raw:
                    analysis_raw = analysis_raw.split("```")[1].split("```")[0]
                analysis = json.loads(analysis_raw)
                
        except Exception as e:
             # Fallback if parsing fails
             print(f"DEBUG: Failed to parse LLM analysis: {analysis_raw}")
             # Return the raw response in the error for debugging
             return f"Error: Could not understand query. Raw LLM output: {analysis_raw[:100]}...", 0.0

        if analysis.get("is_disallowed"):
            return "REJECTION: I cannot answer questions about price predictions, investment advice, or hypothetical scenarios.", 1.0

        symbol = analysis.get("symbol")
        intent = analysis.get("intent")

        if not symbol and intent != "general_knowledge":
            return "I'm not sure which cryptocurrency you are asking about.", 0.0
            
        if not symbol and intent == "general_knowledge":
             # General crypto question
             source = "General Knowledge"
             data = {"info": "General cryptocurrency knowledge only. No live data."}
             # Skip KB/API
        else:
             # Specific coin logic
             if not symbol:
                  return "INSUFFICIENT DATA – Please ask about a specific cryptocurrency.", 1.0

             # 2. information Retrieval
             source = "Knowledge Base"
             data = self.kb.get_coin_data(symbol)
             
             # Check freshness
             needs_api = False
             if not data:
                 needs_api = True
             else:
                 ts_str = data.get("price_timestamp")
                 if ts_str:
                     try:
                         last_update = datetime.datetime.fromisoformat(ts_str.replace("Z", ""))
                         if (datetime.datetime.utcnow() - last_update).total_seconds() > 300: # 5 mins
                              needs_api = True
                     except:
                         needs_api = True
                 else:
                     needs_api = True

             if needs_api:
                 print(f"DEBUG: Fetching from API for {symbol}...")
                 try:
                     api_data = self.api.fetch_coin_details(symbol)
                 except Exception as e:
                     print(f"DEBUG: API Call Failed: {e}")
                     api_data = None
                 if api_data:
                     self.kb.update_coin_data(symbol, api_data)
                     data = api_data
                     source = "FreeCryptoAPI"
                 else:
                     if not data:
                          return f"INSUFFICIENT DATA – Not found in Knowledge Base or API for {symbol}.", 1.0
                     source = "Knowledge Base (Stale)"

        # 3. Answer Generation
        # Now we have 'data'. We ask LLM to formulate the answer based ONLY on this data.
        
        answer_prompt = f"""
        You are a stricly fact-based Crypto Agent.
        
        User Query: {user_input}
        
        Context Data (Source: {source}):
        {json.dumps(data, indent=2)}
        
        Instructions:
        1. Answer the user's question using ONLY the provided Context Data.
        2. If the answer is not in the data, say "INSUFFICIENT DATA".
        3. Do NOT add outside facts.
        4. Be concise.
        """
        
        response_text = self.llm.chat_completion([{"role": "user", "content": answer_prompt}])
        
        # Formatting required by User:
        # "Source: ..."
        # "Confidence: ..."
        
        final_output = f"{response_text}\n\nSource: {source}\nConfidence: 1.0"
        
        # Update Memory
        self.memory.add_turn("user", user_input)
        self.memory.add_turn("assistant", final_output)
        
        return final_output, 1.0
