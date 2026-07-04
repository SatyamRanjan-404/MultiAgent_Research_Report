from typing import Annotated, TypedDict, List
import operator

class ResearchState(TypedDict):
    job_id: str
    query: str
    domain: str
    plan: List[str]
    draft: str
    citations: List[dict]
    feedback: str
    status: str
    current_agent: str
    messages: Annotated[List[str], operator.add]
