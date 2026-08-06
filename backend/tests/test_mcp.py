import pytest
from fastapi.testclient import TestClient
from backend.app.mcp.server import mcp_server_app
from backend.app.core.config import settings
from backend.app.mcp.tools import (
    handle_verify_government_id,
    handle_screen_aml_sanctions,
    handle_fetch_credit_score,
    handle_create_bank_account,
    handle_analyze_device_and_geo,
    MCP_TOOL_REGISTRY
)

mcp_test_client = TestClient(mcp_server_app)

def test_mcp_tool_registry_contains_all_tools():
    assert "verify_government_id" in MCP_TOOL_REGISTRY
    assert "screen_aml_sanctions" in MCP_TOOL_REGISTRY
    assert "fetch_credit_score" in MCP_TOOL_REGISTRY
    assert "create_bank_account" in MCP_TOOL_REGISTRY
    assert "analyze_device_and_geo" in MCP_TOOL_REGISTRY

def test_handle_verify_government_id_valid():
    res = handle_verify_government_id({
        "document_type": "passport",
        "document_number": "P123456789",
        "full_name": "John Doe",
        "dob": "1990-05-15"
    })
    assert res["status"] == "success"
    assert res["verified"] is True
    assert res["confidence_score"] == 98.5

def test_handle_verify_government_id_invalid_type():
    with pytest.raises(ValueError):
        handle_verify_government_id({
            "document_type": "library_card", # invalid type
            "document_number": "P123456789",
            "full_name": "John Doe",
            "dob": "1990-05-15"
        })

def test_handle_screen_aml_sanctions_clean():
    res = handle_screen_aml_sanctions({
        "full_name": "Alice Smith",
        "country": "USA",
        "dob": "1988-10-10"
    })
    assert res["status"] == "clear"
    assert res["ofac_match_score"] == 0.0

def test_handle_screen_aml_sanctions_pep():
    res = handle_screen_aml_sanctions({
        "full_name": "John Politician",
        "country": "USA",
        "dob": "1970-01-01"
    })
    assert res["status"] == "pep_flagged"
    assert res["is_pep"] is True

def test_handle_fetch_credit_score():
    res = handle_fetch_credit_score({
        "ssn_tax_id": "123-45-6789",
        "full_name": "Alice Smith"
    })
    assert res["status"] == "success"
    assert 300 <= res["credit_score"] <= 850

def test_handle_create_bank_account():
    res = handle_create_bank_account({
        "customer_id": "CUST-9988",
        "account_type": "checking",
        "initial_deposit": 500.0
    })
    assert res["status"] == "created"
    assert res["account_number"].startswith("ABC-")
    assert res["opening_balance"] == 500.0

def test_handle_analyze_device_and_geo():
    res = handle_analyze_device_and_geo({
        "customer_id": "CUST-9988",
        "ip_address": "192.168.1.100", # VPN / Local IP
        "device_fingerprint": "FINGERPRINT_123",
        "location": "Tokyo, Japan" # Impossible travel
    })
    assert res["status"] == "flagged"
    assert res["impossible_travel_detected"] is True

def test_mcp_server_auth_failure():
    # Attempt without Bearer token
    response = mcp_test_client.get("/mcp/tools")
    assert response.status_code == 401

def test_mcp_server_auth_success_and_list_tools():
    # Pass valid API key header
    headers = {"Authorization": f"Bearer {settings.MCP_API_KEY}"}
    response = mcp_test_client.get("/mcp/tools", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    assert len(data["tools"]) == 5

def test_mcp_server_execute_tool_via_http():
    headers = {"Authorization": f"Bearer {settings.MCP_API_KEY}"}
    payload = {
        "name": "create_bank_account",
        "arguments": {
            "customer_id": "CUST-1001",
            "account_type": "savings",
            "initial_deposit": 1000.0
        }
    }
    response = mcp_test_client.post("/mcp/execute", headers=headers, json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["isError"] is False
    assert len(data["content"]) > 0
