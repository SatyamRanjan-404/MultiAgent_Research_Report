import os
from litellm import completion

def call_llm(messages, model: str = None, json_mode: bool = False):
    """
    Model router wrapper for LiteLLM.
    Prefers Gemini flash for speed, falls back to Groq if specified.
    """
    if not model:
        # Check env to see which key is available
        if os.getenv("GROQ_API_KEY"):
            model = "groq/llama-3.3-70b-versatile"
        elif os.getenv("GEMINI_API_KEY"):
            model = "gemini/gemini-1.5-flash"
        else:
            model = "groq/llama-3.3-70b-versatile" # Default attempt
            
    kwargs = {
        "model": model,
        "messages": messages,
    }
    
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
        
    try:
        response = completion(**kwargs)
        return response.choices[0].message.content
    except Exception as e:
        print(f"LLM call failed: {e}")
        return f"LLM Error: {e}"
