from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver

from backend.app.agents.state import AgentState
from backend.app.agents.nodes import (
    router_node,
    onboarding_worker_node,
    fraud_worker_node,
    reflection_node,
    account_provisioning_node,
    hitl_node
)

MAX_REFLECTIONS = 3

# Conditional Edge Routers
def route_after_router(state: AgentState) -> Literal["onboarding_worker", "fraud_worker"]:
    return "fraud_worker" if state.get("workflow_type") == "fraud" else "onboarding_worker"

def route_after_reflection(state: AgentState) -> Literal["account_provisioning", "hitl_node", "onboarding_worker", "END"]:
    # 1. Check max reflection recursion limit safety
    if state.get("reflection_count", 0) >= MAX_REFLECTIONS:
        # Gracefully handle failed runs by routing to HITL
        return "hitl_node"
    
    # 2. Route based on reflection evaluation
    if state.get("reflection_passed", False):
        if state.get("workflow_type") == "onboarding":
            return "account_provisioning"
        else:
            return END
    else:
        return "hitl_node"

# Construct StateGraph
builder = StateGraph(AgentState)

# Add Nodes
builder.add_node("router", router_node)
builder.add_node("onboarding_worker", onboarding_worker_node)
builder.add_node("fraud_worker", fraud_worker_node)
builder.add_node("reflection", reflection_node)
builder.add_node("account_provisioning", account_provisioning_node)
builder.add_node("hitl_node", hitl_node)

# Add Edges
builder.add_edge(START, "router")
builder.add_conditional_edges("router", route_after_router)

builder.add_edge("onboarding_worker", "reflection")
builder.add_edge("fraud_worker", "reflection")

builder.add_conditional_edges("reflection", route_after_reflection, {
    "account_provisioning": "account_provisioning",
    "hitl_node": "hitl_node",
    "onboarding_worker": "onboarding_worker",
    END: END
})

builder.add_edge("account_provisioning", END)
builder.add_edge("hitl_node", END)

# Compile Graph with MemorySaver Checkpointer
checkpointer = MemorySaver()
compiled_banking_graph = builder.compile(checkpointer=checkpointer)

# Runner Helper Functions
def run_onboarding_agent_graph(
    session_id: str,
    customer_id: str,
    customer_name: str,
    document_data: Dict[str, Any]
) -> AgentState:
    initial_state: AgentState = {
        "messages": [{"role": "user", "content": f"Initiate onboarding for {customer_name}"}],
        "session_id": session_id,
        "workflow_type": "onboarding",
        "current_agent": "start",
        "customer_id": customer_id,
        "customer_name": customer_name,
        "document_data": document_data,
        "transaction_data": {},
        "risk_score": 0.0,
        "confidence_score": 100.0,
        "reflection_count": 0,
        "reflection_feedback": [],
        "reflection_passed": False,
        "kyc_status": "pending",
        "recommended_product": "",
        "fraud_verdict": "CLEAN",
        "hitl_triggered": False,
        "hitl_reason": "",
        "is_complete": False,
        "account_details": {},
        "reasoning_log": []
    }
    
    config = {"configurable": {"thread_id": session_id}}
    final_state = compiled_banking_graph.invoke(initial_state, config=config)
    return final_state

def run_fraud_agent_graph(
    session_id: str,
    customer_id: str,
    transaction_data: Dict[str, Any]
) -> AgentState:
    initial_state: AgentState = {
        "messages": [{"role": "user", "content": f"Analyze transaction fraud signals for customer {customer_id}"}],
        "session_id": session_id,
        "workflow_type": "fraud",
        "current_agent": "start",
        "customer_id": customer_id,
        "customer_name": "Existing Customer",
        "document_data": {},
        "transaction_data": transaction_data,
        "risk_score": 0.0,
        "confidence_score": 100.0,
        "reflection_count": 0,
        "reflection_feedback": [],
        "reflection_passed": False,
        "kyc_status": "verified",
        "recommended_product": "",
        "fraud_verdict": "CLEAN",
        "hitl_triggered": False,
        "hitl_reason": "",
        "is_complete": False,
        "account_details": {},
        "reasoning_log": []
    }
    
    config = {"configurable": {"thread_id": session_id}}
    final_state = compiled_banking_graph.invoke(initial_state, config=config)
    return final_state
