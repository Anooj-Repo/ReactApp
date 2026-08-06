# Statement of Work (SOW) - Intelligent Customer Onboarding System

## Document Information
- Document Type: SOW
- Title: Enterprise Intelligent Customer Onboarding Platform Statement of Work
- SOW Reference: SOW-2026-ONB-002

## Section 1: Scope of Work
The vendor shall deliver an AI-orchestrated multi-agent onboarding solution for ABC Bank.
Key Deliverables:
- Voice and Chat conversational intake interface.
- Automated document collection & OCR validation via Model Context Protocol (MCP) tools.
- Real-time parallel execution of KYC, AML, Credit Bureau, and Product Recommendation engines.
- Automatic account provisioning in Core Banking upon approval.

## Section 2: Performance & SLA Metrics
- Onboarding Turnaround Time: End-to-end execution completed in under 60 seconds for auto-approved applications (down from 2-5 days legacy baseline).
- Minimum System Availability: 99.95% uptime SLA.
- Explainability: 100% of agent recommendations must include detailed reasoning logs and source policy citations.

## Section 3: Human-in-the-Loop (HITL) Integration
The system must provide an interactive Admin/Analyst Control Center. When AI confidence is below 85.0% or risk score exceeds 25.0, the state must be serialized into SQLite and presented in the HITL queue for manual review and state resumption.
