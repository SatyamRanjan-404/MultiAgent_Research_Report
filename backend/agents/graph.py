from langgraph.graph import StateGraph, END
from agents.state import ResearchState
from agents.nodes import (
    supervisor_node,
    planner_node,
    researcher_node,
    writer_node,
    reviewer_node
)

def build_graph():
    workflow = StateGraph(ResearchState)
    
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)
    
    # The supervisor dictates the flow
    workflow.set_entry_point("supervisor")
    
    workflow.add_edge("planner", "supervisor")
    workflow.add_edge("researcher", "supervisor")
    workflow.add_edge("writer", "supervisor")
    workflow.add_edge("reviewer", "supervisor")
    
    def supervisor_router(state: ResearchState):
        if state.get("status") == "done":
            return END
        return state.get("current_agent")
    
    workflow.add_conditional_edges(
        "supervisor",
        supervisor_router,
        {
            "planner": "planner",
            "researcher": "researcher",
            "writer": "writer",
            "reviewer": "reviewer",
            END: END
        }
    )
    
    return workflow.compile()
