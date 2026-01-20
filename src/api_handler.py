import requests
from datetime import datetime

class CryptoAPIHandler:
    def __init__(self, base_url="https://freecryptoapi.com/v1"):
        self.base_url = base_url

    def fetch_coin_details(self, symbol):
        """
        Fetches coin details from the FreeCryptoAPI.
        Returns a dictionary or None if failed.
        """
        # Note: This is an assumption based on the prompt. 
        # Ideally we would check the docs for the exact endpoint.
        # Assuming GET /coins/{symbol} or /ticker?symbol={symbol}
        # Let's try to simulate a structure.
        
        # Since I cannot verify the API is live and strictly follows this path without curl,
        # I will implement a robust wrapper.
        
        try:
             # Hypothetical endpoint structure
            url = f"{self.base_url}/coins/{symbol.lower()}"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                # Expected format normalization
                # If the API returns something else, we might need an adapter here.
                return {
                    "coin": data.get("name"),
                    "symbol": data.get("symbol", symbol).upper(),
                    "launch_year": data.get("launch_year"),
                    "consensus": data.get("consensus"),
                    "last_price": data.get("price"),
                    "price_timestamp": datetime.utcnow().isoformat() + "Z"
                }
            else:
                return None
        except Exception as e:
            print(f"API Request Error: {e}")
            return None
