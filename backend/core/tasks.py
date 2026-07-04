from core.worker import app
import time
import os
from tavily import TavilyClient

@app.task(bind=True, max_retries=3)
def process_research_subquery(self, query: str, context: dict = None):
    try:
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            # Mock if no key
            print(f"Executing mock subquery (No Tavily Key): {query}")
            time.sleep(2)
            return {"status": "success", "data": [{"url": "http://mock.com", "content": f"Mock data for {query}"}]}
            
        print(f"Executing real Tavily subquery: {query}")
        client = TavilyClient(api_key=tavily_key)
        response = client.search(query=query, search_depth="advanced", max_results=3)
        
        results = [{"url": r.get("url"), "content": r.get("content")} for r in response.get("results", [])]
        return {"status": "success", "data": results}
    except Exception as exc:
        print(f"Task failed, retrying: {exc}")
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
