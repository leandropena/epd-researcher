# EPD Strategy Implementation Charter: AI Automation Phase
**Lead Architect:** Leandro Barreto (Solo Lead)

## Executive Summary: "The So-What"
Automate the synthesis of disparate data silos to provide the EPD team with actionable strategic insights.

## Technical Silos & Integration Points
| Source | Data Type | Strategic Value |
| :--- | :--- | :--- |
| **Snowflake** | Eng Metrics | Predicts roadmap slippage based on velocity. |
| **Salesforce** | Revenue | Quantifies the financial impact of feature delays. |
| **Slack/Glean**| Sentiment | Identifies internal "friction" and human blockers. |

## Immediate Critical Blockers
1. Security: Pending Snowflake OAuth 2.1 approval for agentic access.
2. Privacy: PII Redaction layer requires final validation from Head of Data.
3. Ops: Automated Jira backlog mapping needs "Definition of Done" alignment.