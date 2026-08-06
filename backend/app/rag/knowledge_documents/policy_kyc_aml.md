# ABC Bank KYC and AML Compliance Policy

## Document Information
- Document Type: Policy
- Title: Know Your Customer (KYC) and Anti-Money Laundering (AML) Standard Operating Policy
- Document ID: POL-2026-KYC-001

## Section 1: Customer Identification Program (CIP)
Every new customer onboarding request must undergo CIP verification prior to account creation.
Requirements:
1. Valid government-issued photo ID (Passport, Driver's License, or National ID).
2. Verification of full legal name, date of birth, and residential address.
3. Optical Character Recognition (OCR) confidence score must exceed 85.0%.
If OCR confidence is below 85.0%, the application must be routed to Human-in-the-Loop (HITL) manual review.

## Section 2: Anti-Money Laundering (AML) & Sanctions Screening
1. All customers must be screened against OFAC (Office of Foreign Assets Control) SDN lists and global PEP (Politically Exposed Persons) databases.
2. Any exact match against OFAC sanctions results in immediate application rejection and mandatory SAR (Suspicious Activity Report) filing within 24 hours.
3. PEP matches require Senior Compliance Officer sign-off via HITL escalation.

## Section 3: Risk Scoring & Approval Thresholds
- Low Risk (Score < 25.0): Auto-approval permitted if confidence > 85.0%.
- Medium Risk (25.0 <= Score <= 85.0): Triggers Human-in-the-Loop (HITL) mandatory review.
- High Risk (Score > 85.0): Automatic rejection or security block.
