# DataSentinel AI

**Agentic AI for Data Pipeline Incident Investigation and Safe Recovery**

DataSentinel AI is a portfolio project exploring how agentic AI can investigate data pipeline incidents using structured evidence, deterministic diagnostic tools, and bounded reasoning workflows.

Instead of acting as an unrestricted autonomous operations bot, DataSentinel is designed to produce evidence-backed root-cause hypotheses and safe recovery proposals, with human approval required before remediation.

> **Project status:** Under active development.

## Problem

Data pipeline failures can be difficult to investigate because useful information is scattered across logs, schemas, data-quality reports, pipeline dependencies, and historical incidents.

DataSentinel aims to bring this evidence together to help engineers investigate incidents more systematically.

## Planned capabilities

- **Schema drift detection:** Identify added, removed, and changed columns.
- **Data-quality diagnostics:** Investigate null spikes, duplicates, invalid values, and distribution anomalies.
- **Pipeline failure investigation:** Correlate upstream failures with downstream symptoms.
- **Evidence-grounded investigation:** Associate diagnostic findings with traceable evidence identifiers.
- **Agentic investigation:** Use a bounded LangGraph workflow to select tools, gather evidence, verify hypotheses, and abstain when evidence is insufficient.
- **Safe recovery proposals:** Generate recommendations for human review; the initial implementation will simulate remediation rather than modify production systems.
- **Evaluation:** Compare a single-pass LLM, a tool-augmented LLM, and the iterative agent workflow on a controlled benchmark.

## Architecture (planned)

```text
Incident Report
      |
      v
   FastAPI
      |
      v
 LangGraph Orchestrator
      |
      +----------------------+
      |                      |
      v                      v
Diagnostic Tools        Evidence Retrieval
      |                      |
      +----------+-----------+
                 |
                 v
        Root-Cause Hypotheses
                 |
                 v
             Verifier
                 |
          +------+------+
          |             |
      Investigate     Abstain
          |
          v
     Recovery Plan
          |
          v
    Human Approval
          |
          v
  Simulated Remediation