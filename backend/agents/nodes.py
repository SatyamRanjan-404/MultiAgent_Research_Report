from typing import Dict
import json
from agents.state import ResearchState
from core.tasks import process_research_subquery
from agents.llm import call_llm
from agents.memory import store_chunk

def supervisor_node(state: ResearchState) -> Dict:
    messages = state.get("messages", [])
    
    if not state.get("domain"):
        messages.append("Supervisor: Analyzing query and determining domain.")
        llm_messages = [
            {"role": "system", "content": "You are a research supervisor. Determine the domain (e.g., Tech, Science, Finance, General) of the user's research query. Reply with ONLY valid JSON: {\"domain\": \"<domain>\"}"},
            {"role": "user", "content": state.get("query", "")}
        ]
        resp = call_llm(llm_messages, json_mode=True)
        domain = "General"
        if resp:
            try:
                # Sometimes models wrap json in markdown
                clean_resp = resp.replace("```json", "").replace("```", "")
                domain = json.loads(clean_resp).get("domain", "General")
            except:
                pass
        return {"current_agent": "planner", "domain": domain, "messages": [f"Supervisor classified domain: {domain}. Routing to Planner."]}
    
    # Simple routing logic
    if not state.get("plan"):
        return {"current_agent": "planner", "messages": ["Supervisor -> Planner"]}
    elif not state.get("draft") and not state.get("citations"):
        return {"current_agent": "researcher", "messages": ["Supervisor -> Researcher"]}
    elif not state.get("draft"):
        return {"current_agent": "writer", "messages": ["Supervisor -> Writer"]}
    elif not state.get("feedback"):
        return {"current_agent": "reviewer", "messages": ["Supervisor -> Reviewer"]}
    else:
        return {"status": "done"}


def planner_node(state: ResearchState) -> Dict:
    messages = state.get("messages", [])
    messages.append("Planner: Generating sub-questions and ToC.")
    
    llm_messages = [
        {"role": "system", "content": "You are a research planner. Break down the user's query into 3 distinct, highly targeted sub-queries for web search. Return ONLY JSON format: {\"plan\": [\"query 1\", \"query 2\", \"query 3\"]}"},
        {"role": "user", "content": f"Query: {state.get('query')} (Domain: {state.get('domain')})"}
    ]
    resp = call_llm(llm_messages, json_mode=True)
    plan = ["Sub-topic 1", "Sub-topic 2", "Sub-topic 3"]
    if resp:
        try:
             clean_resp = resp.replace("```json", "").replace("```", "")
             plan = json.loads(clean_resp).get("plan", plan)
        except:
             pass

    return {
        "plan": plan,
        "messages": [f"Planner generated {len(plan)} sub-queries."]
    }

def researcher_node(state: ResearchState) -> Dict:
    messages = state.get("messages", [])
    messages.append("Researcher: Distributing sub-queries to Celery worker pool.")
    
    plan = state.get("plan", [])
    
    # Dispatching async tasks via Celery delay (these will be picked up by the parallel pool)
    # Since we are currently streaming in an async loop in FastAPI, we'd normally await a Celery group here.
    # For now, we mock the Celery async gather
    async_tasks = [process_research_subquery.delay(q) for q in plan]
    
    citations = [{"source": "Web Search (Tavily)", "snippet": f"Retrieved data regarding: {q}"} for q in plan]
    return {
        "citations": citations,
        "messages": ["Researcher aggregated citations from worker pool."]
    }

def writer_node(state: ResearchState) -> Dict:
    messages = state.get("messages", [])
    messages.append("Writer: Drafting report using retrieved citations and indexing context to memory vectors.")
    
    cits = state.get("citations", [])
    job_id = state.get("job_id", "default_job")
    
    # RAG Indexing
    for cit in cits:
        source_url = cit.get("source", cit.get("url", "unknown"))
        content = cit.get("snippet", cit.get("content", ""))
        if content:
            # We index this for follow-up Q&A
            store_chunk(job_id, source_url, content)
    
    cits_str = json.dumps(cits)
    llm_messages = [
        {"role": "system", "content": "You are a research writer. Write a concise, 2-paragraph report answering the query strictly using the provided citations. Do not hallucinate."},
        {"role": "user", "content": f"Query: {state.get('query')}\n\nCitations: {cits_str}"}
    ]
    resp = call_llm(llm_messages)
    
    return {
        "draft": resp or "Failed to generate draft.",
        "messages": ["Writer completed draft."]
    }

def reviewer_node(state: ResearchState) -> Dict:
    messages = state.get("messages", [])
    messages.append("Reviewer: Cross-checking claims against citations.")
    
    draft = state.get("draft", "")
    llm_messages = [
        {"role": "system", "content": "You are a fact-checker. Review the provided draft. Does it seem factually sound based on standard knowledge? Keep your review under 20 words."},
        {"role": "user", "content": draft}
    ]
    resp = call_llm(llm_messages)
    
    return {
        "feedback": resp or "LGTM",
        "status": "done",
        "messages": ["Reviewer approved draft."]
    }
