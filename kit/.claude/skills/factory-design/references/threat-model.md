<!-- kit-owned: docs-factory -->
# Threat model checklist

## 1. What are we working on?

Data-flow diagram with every trust boundary marked: internet, tenant, service, database, third party, AI model,
agent tools. List the assets (data classes, money, credentials, model weights, prompts).

## 2. What can go wrong?

| Lens | Apply to | Questions |
|---|---|---|
| STRIDE | every element at a trust boundary | Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege |
| LINDDUN | flows of personal data | Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance |
| OWASP Top 10 for LLM Applications | any model call | prompt injection, sensitive information disclosure, supply chain, data and model poisoning, improper output handling, excessive agency, system prompt leakage, vector and embedding weaknesses, misinformation, unbounded consumption |
| OWASP Top 10 for Agentic Applications, MITRE ATLAS | agents with tools | goal hijack, tool misuse, privilege compromise, memory poisoning, cascading failures |
| STPA or FMEA | where people can be harmed | unsafe control actions, failure modes and effects |

Untrusted text (reviews, web pages, emails, issues) must never share a context with private data and a tool with an
outside effect (§9.8): check every agent flow for that triangle.

## 3. What are we going to do about it?

One row per threat: mitigation, the REQ that makes it testable, how it is verified, state (open, mitigated,
accepted by a named person).

## 4. Did we do a good job?

Who reviewed it; which earlier incident or postmortem it accounts for; the next review date (12 months at most).
