import os, sys
from dotenv import load_dotenv
load_dotenv()
from agents.llm import call_llm

messages = [{'role': 'system', 'content': 'You must reply with JSON.'}, {'role': 'user', 'content': 'Say JSON'}]
try:
    res = call_llm(messages, json_mode=True)
    print('JSON mode result:', res)
except Exception as e:
    print('Exception:', e)
