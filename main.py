from core.schemas import HistoricalIncident,ActiveIncident,IncidentSeverity,RecommendedMitigation
from core.matcher import KeywordIncidentMatcher
from core.llm import MockLLMClient

def run_incident_pipeline():
    print("--- Starting Production Incident Analyzer Pipeline (Dry-Run) ---")

    mock_history = [
        HistoricalIncident(
            service_name="payment-service",
            error_message="Database connection timeout",
            severity=IncidentSeverity.HIGH,
            root_cause="Connection pool exhaustion",
            resolution_steps="Increased max connections in configuration."
        ),
        HistoricalIncident(
            service_name="auth-service",
            error_message="JWT token expired",
            severity=IncidentSeverity.LOW,
            root_cause="Clock skew on server",
            resolution_steps="Synchronized NTP daemon sync."
        )
    ]

    live_incident = ActiveIncident(
        service_name="payment-service",
        error_message="Slow response times during checkout",
        severity=IncidentSeverity.MEDIUM
    )
    print(f"[Ingestion] New Active Incident Detected: {live_incident.service_name} ({live_incident.severity})")

    matcher = KeywordIncidentMatcher()
    llm_client = MockLLMClient()

    print("[Matching] Scanning historical logs for context...")
    matched_context = matcher.find_similar_incidents(active_incident=live_incident, history=mock_history)
    print(f"[Matching] Found {len(matched_context)} relevant historical incidents.")

    print("[Inference] Forwarding incident and historical context to LLM Engine...")
    recommendation = llm_client.generate_mitigation(active_incident=live_incident, context=matched_context)

    print("\n=== AUTOMATED MITIGATION RECOMMENDATION ===")
    print(f"Predicted Root Cause : {recommendation.predicted_root_cause}")
    print(f"Confidence Score     : {recommendation.confidence_score * 100}%")
    print(f"Risk Assessment Level: {recommendation.risk_level}")
    print("Action Items:")
    for item in recommendation.action_items:
        print(f"  - {item}")
    print("===========================================")


if __name__ == "__main__":
    run_incident_pipeline()