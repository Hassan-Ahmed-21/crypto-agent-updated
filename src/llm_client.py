import os
try:
    from huggingface_hub import InferenceClient
except ImportError:
    InferenceClient = None
    import requests

class LLMClient:
    def __init__(self, api_key=None, model="mistralai/Mistral-7B-Instruct-v0.2"):
        # Allow passing key or get from env
        self.api_key = api_key or os.getenv("HUGGINGFACE_API_KEY") or os.getenv("HF_TOKEN")
        self.model = model
        
        if not self.api_key:
            print("Warning: No API Key provided for LLMClient (HUGGINGFACE_API_KEY).")
        
        self.client = None
        if self.api_key and InferenceClient:
            self.client = InferenceClient(api_key=self.api_key)

    def chat_completion(self, messages, temperature=0.1, model=None):
        """
        Wrapper for chat completion using HuggingFace.
        messages: list of {"role":Str, "content":Str}
        """
        if not self.api_key:
            return "Error: LLM API Key missing."
            
        target_model = model or self.model
        
        # Format prompt for basic models if needed, but InferenceClient handles chat messages for many models now.
        # Mistral Instruct expects specific formatting if doing raw generation, 
        # but client.chat_completion is available in newer huggingface_hub.
        
        try:
            if self.client:
                # Use huggingface_hub InferenceClient chat capability
                try:
                    response = self.client.chat_completion(
                        model=target_model,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=500
                    )
                    return response.choices[0].message.content.strip()
                except AttributeError:
                    # Fallback for older huggingface_hub that doesn't have chat_completion
                    # Or validation error. We might need to manually format prompt.
                    # For now, let's try strict text_generation with a basic formatter if chat fails.
                    return self._fallback_generation(messages, target_model, temperature)
            else:
                 # Requests fallback
                 return self._requests_generation(messages, target_model, temperature)

        except Exception as e:
             return f"LLM Error: {e}"

    def _requests_generation(self, messages, model, temperature):
        # Basic raw HTTP fallback
        url = f"https://api-inference.huggingface.co/models/{model}"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        
        # Simple prompt construction
        prompt = ""
        for msg in messages:
             prompt += f"<{msg['role']}>\n{msg['content']}\n"
        prompt += "<assistant>\n"
        
        payload = {
            "inputs": prompt,
            "parameters": {"temperature": temperature, "max_new_tokens": 500, "return_full_text": False}
        }
        
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
             return response.json()[0]["generated_text"].strip()
        else:
             return f"Error {response.status_code}: {response.text}"

    def _fallback_generation(self, messages, model, temperature):
        # Manual prompt formatting for InferenceClient.text_generation
        prompt = ""
        for msg in messages:
             role = msg['role']
             # basic instruction format
             if role == "system":
                 prompt += f"System: {msg['content']}\n"
             elif role == "user":
                 prompt += f"User: {msg['content']}\n"
             elif role == "assistant":
                 prompt += f"Assistant: {msg['content']}\n"
        prompt += "Assistant: "
        
        return self.client.text_generation(
            prompt, 
            model=model, 
            temperature=temperature, 
            max_new_tokens=500
        )
