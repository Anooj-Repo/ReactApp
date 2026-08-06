from typing import Dict, Any, List
from pydantic import BaseModel, Field, field_validator

# ---------------------------------------------------------
# Pydantic Input Validation Models
# ---------------------------------------------------------

class GovIDVerifyInput(BaseModel):
    document_type: str = Field(..., description="Type of document: passport, drivers_license, national_id")
    document_number: str = Field(..., min_length=4, description="Unique government ID/passport number")
    full_name: str = Field(..., min_length=2, description="Full legal name of document holder")
    dob: str = Field(..., description="Date of birth in YYYY-MM-DD format")

    @field_validator("document_type")
    def validate_doc_type(cls, v):
        allowed = ["passport", "drivers_license", "national_id"]
        if v.lower() not in allowed:
            raise ValueError(f"document_type must be one of: {allowed}")
        return v.lower()

class AMLScreenInput(BaseModel):
    full_name: str = Field(..., min_length=2, description="Full legal name of individual to screen")
    country: str = Field(..., min_length=2, description="ISO country code or country name")
    dob: str = Field(..., description="Date of birth in YYYY-MM-DD format")

class CreditScoreInput(BaseModel):
    ssn_tax_id: str = Field(..., min_length=4, description="SSN or Tax Identification Number")
    full_name: str = Field(..., min_length=2, description="Full legal name of credit applicant")

class AccountCreationInput(BaseModel):
    customer_id: str = Field(..., description="Verified customer ID in banking database")
    account_type: str = Field(..., description="Type of account: checking, savings, corporate")
    initial_deposit: float = Field(..., ge=0.0, description="Initial account deposit amount")

    @field_validator("account_type")
    def validate_account_type(cls, v):
        allowed = ["checking", "savings", "corporate"]
        if v.lower() not in allowed:
            raise ValueError(f"account_type must be one of: {allowed}")
        return v.lower()

class FraudSignalsInput(BaseModel):
    customer_id: str = Field(..., description="Customer ID associated with transaction")
    ip_address: str = Field(..., description="IPv4 or IPv6 address of transaction request")
    device_fingerprint: str = Field(..., description="Unique browser/device hardware fingerprint")
    location: str = Field(..., description="Current transaction location string (City, Country)")

# ---------------------------------------------------------
# Tool Handlers Execution Logic
# ---------------------------------------------------------

def handle_verify_government_id(data: Dict[str, Any]) -> Dict[str, Any]:
    validated = GovIDVerifyInput(**data)
    # Check for known mock test cases or valid numbers
    is_valid = not validated.document_number.endswith("000")
    confidence = 98.5 if is_valid else 42.0
    return {
        "tool": "verify_government_id",
        "status": "success" if is_valid else "flagged",
        "verified": is_valid,
        "confidence_score": confidence,
        "ocr_extracted_name": validated.full_name.upper(),
        "document_type": validated.document_type,
        "document_number": validated.document_number,
        "issue_country": "USA",
        "expiration_date": "2030-12-31"
    }

def handle_screen_aml_sanctions(data: Dict[str, Any]) -> Dict[str, Any]:
    validated = AMLScreenInput(**data)
    # Mock screening against watchlists
    is_pep = "pep" in validated.full_name.lower() or "politician" in validated.full_name.lower()
    is_sanctioned = "sanction" in validated.full_name.lower() or "blocked" in validated.full_name.lower()
    
    match_score = 95.0 if is_sanctioned else (75.0 if is_pep else 0.0)
    status = "clear" if match_score == 0.0 else ("pep_flagged" if is_pep else "sanctions_match")
    
    return {
        "tool": "screen_aml_sanctions",
        "status": status,
        "ofac_match_score": match_score,
        "is_pep": is_pep,
        "is_sanctioned": is_sanctioned,
        "screening_timestamp": "2026-08-04T15:30:00Z",
        "matched_lists": ["OFAC_SDN", "PEP_GLOBAL"] if is_sanctioned else ([] if not is_pep else ["PEP_GLOBAL"])
    }

def handle_fetch_credit_score(data: Dict[str, Any]) -> Dict[str, Any]:
    validated = CreditScoreInput(**data)
    # Determine mock credit score based on SSN end digit
    last_digit = int(validated.ssn_tax_id[-1]) if validated.ssn_tax_id[-1].isdigit() else 7
    credit_score = 600 + (last_digit * 25)
    credit_tier = "Excellent" if credit_score >= 750 else ("Good" if credit_score >= 680 else "Fair")

    return {
        "tool": "fetch_credit_score",
        "status": "success",
        "credit_score": credit_score,
        "credit_tier": credit_tier,
        "debt_to_income_ratio": 0.24,
        "open_credit_lines": 5,
        "bankruptcies_recorded": 0
    }

def handle_create_bank_account(data: Dict[str, Any]) -> Dict[str, Any]:
    validated = AccountCreationInput(**data)
    account_number = f"ABC-{abs(hash(validated.customer_id)) % 1000000000:09d}"
    routing_number = "121000358"
    
    return {
        "tool": "create_bank_account",
        "status": "created",
        "customer_id": validated.customer_id,
        "account_number": account_number,
        "routing_number": routing_number,
        "account_type": validated.account_type,
        "opening_balance": validated.initial_deposit,
        "currency": "USD"
    }

def handle_analyze_device_and_geo(data: Dict[str, Any]) -> Dict[str, Any]:
    validated = FraudSignalsInput(**data)
    is_vpn = "vpn" in validated.ip_address.lower() or validated.ip_address.startswith("10.") or validated.ip_address.startswith("192.168.")
    is_impossible_travel = "tokyo" in validated.location.lower() or "london" in validated.location.lower()
    
    risk_score = 85.0 if is_impossible_travel else (45.0 if is_vpn else 10.0)
    
    return {
        "tool": "analyze_device_and_geo",
        "status": "flagged" if risk_score > 50.0 else "clean",
        "risk_score": risk_score,
        "is_vpn_or_proxy": is_vpn,
        "impossible_travel_detected": is_impossible_travel,
        "device_trust_score": 95.0 if risk_score < 50.0 else 30.0,
        "geo_location": validated.location,
        "ip_address": validated.ip_address
    }

# ---------------------------------------------------------
# Tool Registry Map for MCP Server
# ---------------------------------------------------------

MCP_TOOL_REGISTRY = {
    "verify_government_id": {
        "description": "Parses and validates government-issued ID documents (Passport, Driver License, National ID) with OCR and checksum verification.",
        "input_schema": GovIDVerifyInput.model_json_schema(),
        "handler": handle_verify_government_id
    },
    "screen_aml_sanctions": {
        "description": "Screens individuals against global OFAC sanctions, Politically Exposed Persons (PEP) watchlists, and adverse media databases.",
        "input_schema": AMLScreenInput.model_json_schema(),
        "handler": handle_screen_aml_sanctions
    },
    "fetch_credit_score": {
        "description": "Queries credit bureaus for credit score ratings, debt-to-income ratios, and financial history.",
        "input_schema": CreditScoreInput.model_json_schema(),
        "handler": handle_fetch_credit_score
    },
    "create_bank_account": {
        "description": "Provisions core banking accounts with routing numbers, account numbers, and ledger initializations.",
        "input_schema": AccountCreationInput.model_json_schema(),
        "handler": handle_create_bank_account
    },
    "analyze_device_and_geo": {
        "description": "Analyzes device fingerprints, Geo-IP locations, proxy/VPN signals, and impossible travel patterns for fraud prevention.",
        "input_schema": FraudSignalsInput.model_json_schema(),
        "handler": handle_analyze_device_and_geo
    }
}
