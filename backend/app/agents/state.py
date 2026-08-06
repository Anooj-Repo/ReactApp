from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    messages: Annotated[List[Dict[str, Any]], add_messages]
    session_id: str
    workflow_type: str # "onboarding" or "fraud"
    current_agent: str
    customer_id: str
    customer_name: str
    
    # Input payloads
    document_data: Dict[str, Any]
    transaction_data: Dict[str, Any]

    # Scores
    risk_score: float
    confidence_score: float

    # Reflection state
    reflection_count: int
    reflection_feedback: List[str]
    reflection_passed: bool

    # Intermediate statuses
    kyc_status: str
    recommended_product: str
    fraud_verdict: str

    # Decision flags
    hitl_triggered: bool
    hitl_reason: str
    is_complete: bool
    
    # Output records
    account_details: Dict[str, Any]
    reasoning_log: List[str]
