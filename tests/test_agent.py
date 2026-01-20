import unittest
from unittest.mock import MagicMock, patch
from src.processor import QueryProcessor
from src.kb_handler import KBHandler

class TestCryptoAgent(unittest.TestCase):
    
    def setUp(self):
        # Mock LLM to avoid needing real API key for tests
        self.mock_llm_patcher = patch('src.processor.LLMClient')
        self.mock_llm_cls = self.mock_llm_patcher.start()
        self.mock_llm_instance = self.mock_llm_cls.return_value
        
        # Mock API to avoid external calls
        self.mock_api_patcher = patch('src.processor.CryptoAPIHandler')
        self.mock_api_cls = self.mock_api_patcher.start()
        self.mock_api_instance = self.mock_api_cls.return_value
        
        self.processor = QueryProcessor(kb_path="data/test_kb.json")
        
        # Setup specific mock return values for scenarios
    
    def tearDown(self):
        self.mock_llm_patcher.stop()
        self.mock_api_patcher.stop()

    def test_kb_hit(self):
        # Scenario: User asks about Bitcoin. It's in KB.
        # Mock LLM analyzing intent
        self.mock_llm_instance.chat_completion.side_effect = [
            '{"symbol": "BTC", "intent": "metadata"}', # Analysis
            'Bitcoin was launched in 2009. Source: Knowledge Base' # Answer generation
        ]
        
        # Mock KB having data
        with patch.object(KBHandler, 'get_coin_data', return_value={
            "coin": "Bitcoin", "symbol": "BTC", "launch_year": 2009,
            "price_timestamp": "2099-01-01T00:00:00Z" # Future date to ensure freshness
        }):
            response, conf = self.processor.process_query("Tell me about Bitcoin")
            
            print(f"\n[Test KB Hit] Response: {response}")
            self.assertIn("Source: Knowledge Base", response)

    def test_api_fallback(self):
        # Scenario: User asks about Solana (not in KB).
        self.mock_llm_instance.chat_completion.side_effect = [
            '{"symbol": "SOL", "intent": "price"}', 
            'Solana is $100. Source: FreeCryptoAPI'
        ]
        
        # Mock KB missing data
        with patch.object(KBHandler, 'get_coin_data', return_value=None):
             # Mock API return
             self.mock_api_instance.fetch_coin_details.return_value = {
                 "coin": "Solana", "symbol": "SOL", "price": 100
             }
             
             response, conf = self.processor.process_query("Price of SOL?")
             print(f"\n[Test API Fallback] Response: {response}")
             self.assertIn("Source: FreeCryptoAPI", response)

    def test_rejection(self):
        # Scenario: Disallowed question
        self.mock_llm_instance.chat_completion.side_effect = [
            '{"is_disallowed": true}'
        ]
        
        response, conf = self.processor.process_query("Will BTC hit 100k?")
        print(f"\n[Test Rejection] Response: {response}")
        self.assertIn("REJECTION", response)

if __name__ == '__main__':
    unittest.main()
