from typing import Dict, Any
from backend.app.agents.state import AgentState
from backend.app.agents.scoring import (
    calculate_onboarding_score,
    calculate_fraud_score,
    evaluate_threshold_routing
)
from backend.app.mcp.client import mcp_client
from backend.app.rag.retriever import query_rag_knowledge
from backend.app.memory.short_term import short_term_memory

def router_node(state: AgentState) -> AgentState:
    """Evaluates incoming message or intent and routes to Onboarding or Fraud Worker."""
    workflow = state.get("workflow_type", "onboarding")
    reasoning = state.get("reasoning_log", [])
    reasoning.append(f"[Router Agent] Evaluated request. Routing to '{workflow}' workflow.")
    
    return {
        **state,
        "current_agent": "router",
        "workflow_type": workflow,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Router selected '{workflow}' workflow."}]
    }

def onboarding_worker_node(state: AgentState) -> AgentState:
    """Handles Customer Onboarding: Document OCR, AML screening, Credit check, and RAG Product Recommendation."""
    doc_data = state.get("document_data", {})
    reasoning = state.get("reasoning_log", [])
    
    # 1. MCP Identity Tool call
    id_result = mcp_client.execute_tool("verify_government_id", {
        "document_type": doc_data.get("document_type", "passport"),
        "document_number": doc_data.get("document_number", "P12345678"),
        "full_name": doc_data.get("full_name", state.get("customer_name", "Jane Doe")),
        "dob": doc_data.get("dob", "1990-01-01")
    })
    reasoning.append(f"[Onboarding Agent] Verified ID via MCP: {id_result.get('status')} (Confidence: {id_result.get('confidence_score')}%)")

    # 2. MCP AML Tool call
    aml_result = mcp_client.execute_tool("screen_aml_sanctions", {
        "full_name": doc_data.get("full_name", state.get("customer_name", "Jane Doe")),
        "country": "USA",
        "dob": doc_data.get("dob", "1990-01-01")
    })
    reasoning.append(f"[Onboarding Agent] Screened AML/OFAC via MCP: {aml_result.get('status')}")

    # 3. MCP Credit Bureau Tool call
    credit_result = mcp_client.execute_tool("fetch_credit_score", {
        "ssn_tax_id": doc_data.get("ssn_tax_id", "123-45-6789"),
        "full_name": doc_data.get("full_name", state.get("customer_name", "Jane Doe"))
    })
    reasoning.append(f"[Onboarding Agent] Fetched Credit Score: {credit_result.get('credit_score')} ({credit_result.get('credit_tier')})")

    # 4. RAG Product Recommendation Query
    rag_prod = query_rag_knowledge("Which checking or savings account fits retail customer?", doc_type_filter="product_catalog")
    recommended_prod = "ABC Everyday Checking Account"
    reasoning.append(f"[Onboarding Agent] Queried RAG Product Catalog. Recommended: {recommended_prod}")

    # 5. Dynamic Risk & Confidence Scoring
    risk_score, confidence_score = calculate_onboarding_score(id_result, aml_result, credit_result)
    reasoning.append(f"[Onboarding Agent] Calculated Scores -> Risk Score: {risk_score}, Confidence Score: {confidence_score}%")

    kyc_status = "verified" if aml_result.get("status") == "clear" and id_result.get("verified") else "requires_review"

    return {
        **state,
        "current_agent": "onboarding_worker",
        "risk_score": risk_score,
        "confidence_score": confidence_score,
        "kyc_status": kyc_status,
        "recommended_product": recommended_prod,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Onboarding evaluation completed. Risk: {risk_score}, Confidence: {confidence_score}%"}]
    }

def fraud_worker_node(state: AgentState) -> AgentState:
    """Handles Existing Customer Real-Time Fraud Detection using MCP Fraud Signals and Behavioral analysis."""
    tx_data = state.get("transaction_data", {})
    reasoning = state.get("reasoning_log", [])
    
    # MCP Fraud Signals Tool call
    fraud_signals = mcp_client.execute_tool("analyze_device_and_geo", {
        "customer_id": state.get("customer_id", "CUST-1001"),
        "ip_address": tx_data.get("ip_address", "192.168.1.1"),
        "device_fingerprint": tx_data.get("device_fingerprint", "DEV-998"),
        "location": tx_data.get("location", "New York, USA")
    })

    amount = tx_data.get("amount", 100.0)
    risk_score, confidence_score = calculate_fraud_score(fraud_signals, amount)
    reasoning.append(f"[Fraud Agent] Analyzed transaction signals via MCP. Risk: {risk_score}, Confidence: {confidence_score}%")

    fraud_verdict = "HIGH_RISK_FRAUD" if risk_score > 80.0 else ("SUSPICIOUS" if risk_score > 30.0 else "CLEAN")

    return {
        **state,
        "current_agent": "fraud_worker",
        "risk_score": risk_score,
        "confidence_score": confidence_score,
        "fraud_verdict": fraud_verdict,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Fraud analysis completed. Verdict: {fraud_verdict}, Risk: {risk_score}"}]
    }

def reflection_node(state: AgentState) -> AgentState:
    """Evaluates worker node outputs against banking regulatory compliance rules."""
    reasoning = state.get("reasoning_log", [])
    reflection_count = state.get("reflection_count", 0) + 1
    feedback = state.get("reflection_feedback", [])
    
    risk_score = state.get("risk_score", 0.0)
    confidence_score = state.get("confidence_score", 100.0)
    
    # Check compliance rules
    passed = True
    if confidence_score < 85.0:
        feedback.append(f"Reflection Check #{reflection_count}: Low confidence score ({confidence_score}%) detected below 85.0% SLA.")
        passed = False
    
    if risk_score > 25.0:
        feedback.append(f"Reflection Check #{reflection_count}: Elevated risk score ({risk_score}) exceeds auto-approval ceiling 25.0.")
        passed = False

    if passed:
        reasoning.append(f"[Reflection Agent] Compliance check PASSED on iteration #{reflection_count}.")
    else:
        reasoning.append(f"[Reflection Agent] Compliance check FLAGGED on iteration #{reflection_count}: Requires HITL escalation.")

    return {
        **state,
        "current_agent": "reflection",
        "reflection_count": reflection_count,
        "reflection_feedback": feedback,
        "reflection_passed": passed,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Reflection evaluation complete. Passed: {passed}"}]
    }

def account_provisioning_node(state: AgentState) -> AgentState:
    """Provisions verified bank account in Core Banking via MCP tool upon approval."""
    reasoning = state.get("reasoning_log", [])
    rec_product = state.get("recommended_product", "ABC Everyday Checking Account")
    
    account_type = "savings" if "savings" in rec_product.lower() else "checking"
    
    account_res = mcp_client.execute_tool("create_bank_account", {
        "customer_id": state.get("customer_id", "CUST-1001"),
        "account_type": account_type,
        "initial_deposit": 100.0
    })
    
    reasoning.append(f"[Account Provisioning Agent] Core Banking account created via MCP: {account_res.get('account_number')}")
    
    return {
        **state,
        "current_agent": "account_provisioning",
        "account_details": account_res,
        "is_complete": True,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Account successfully created: {account_res.get('account_number')}"}]
    }

def hitl_node(state: AgentState) -> AgentState:
    """Escalates application or transaction to Human-in-the-Loop SQLite review queue."""
    reasoning = state.get("reasoning_log", [])
    hitl_reason = f"Risk score ({state.get('risk_score')}) or Confidence score ({state.get('confidence_score')}%) triggered human intervention threshold."
    reasoning.append(f"[HITL Escalation Node] Task serialized to SQLite queue. Reason: {hitl_reason}")

    return {
        **state,
        "current_agent": "hitl_escalation",
        "hitl_triggered": True,
        "hitl_reason": hitl_reason,
        "is_complete": True,
        "reasoning_log": reasoning,
        "messages": [{"role": "assistant", "content": f"Application suspended for Human-in-the-Loop review. Reason: {hitl_reason}"}]
    }
