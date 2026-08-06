from typing import Dict, Any, Tuple
from backend.app.core.config import settings

def calculate_onboarding_score(
    id_result: Dict[str, Any],
    aml_result: Dict[str, Any],
    credit_result: Dict[str, Any]
) -> Tuple[float, float]:
    """Calculates (risk_score, confidence_score) for customer onboarding."""
    # Confidence score evaluation
    ocr_confidence = id_result.get("confidence_score", 50.0)
    id_valid = id_result.get("verified", False)
    
    confidence = ocr_confidence if id_valid else min(ocr_confidence, 40.0)

    # Risk score evaluation
    ofac_score = aml_result.get("ofac_match_score", 0.0)
    is_pep = aml_result.get("is_pep", False)
    credit_score = credit_result.get("credit_score", 650)

    risk = 0.0
    if ofac_score > 50.0:
        risk += 90.0
    elif is_pep:
        risk += 45.0
    
    if credit_score < 600:
        risk += 35.0
    elif credit_score < 680:
        risk += 15.0

    return min(round(risk, 2), 100.0), max(round(confidence, 2), 0.0)

def calculate_fraud_score(
    fraud_signals: Dict[str, Any],
    transaction_amount: float
) -> Tuple[float, float]:
    """Calculates (risk_score, confidence_score) for existing customer transactions."""
    base_risk = fraud_signals.get("risk_score", 10.0)
    is_vpn = fraud_signals.get("is_vpn_or_proxy", False)
    is_impossible = fraud_signals.get("impossible_travel_detected", False)
    
    risk = base_risk
    if is_impossible:
        risk = max(risk, 90.0)
    elif is_vpn:
        risk = max(risk, 50.0)
    
    if transaction_amount > 10000.0:
        risk += 20.0
    elif transaction_amount > 5000.0:
        risk += 10.0

    device_trust = fraud_signals.get("device_trust_score", 80.0)
    confidence = device_trust

    return min(round(risk, 2), 100.0), max(round(confidence, 2), 0.0)

def evaluate_threshold_routing(risk_score: float, confidence_score: float) -> str:
    """Evaluates calculated risk and confidence against dynamic config thresholds."""
    if risk_score >= settings.AUTO_BLOCK_MIN_RISK:
        return "BLOCK"
    elif risk_score <= settings.AUTO_APPROVE_MAX_RISK and confidence_score >= settings.AUTO_APPROVE_MIN_CONFIDENCE:
        return "APPROVE"
    else:
        return "HITL_REQUIRED"
