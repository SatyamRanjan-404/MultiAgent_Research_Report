import os, sys
from dotenv import load_dotenv
load_dotenv()
from agents.llm import call_llm
llm_messages = [{'role': 'system', 'content': 'You are a research writer. Write a concise, 2-paragraph report answering the query strictly using the provided citations. Do not hallucinate.'}, {'role': 'user', 'content': 'Query: test query\n\nCitations: [{"source": "Web Search (Tavily)", "snippet": "Retrieved data regarding: Sub-topic 1"}]'}]
res = call_llm(llm_messages)
print('WRITER LLM RESPONSE:', res)
