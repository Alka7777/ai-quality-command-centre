# AI Quality Command Centre — Hackathon Demo

A small Streamlit prototype that demonstrates a coordinated PDP quality-review workflow using four specialist checks and an independent decision-judge function.

## Included agents
1. Product Data Agent — compares selected specifications in approved reference text against supplied PDP text.
2. Content Agent — detects placeholder content and missing required terms.
3. Visual Agent — compares expected and staging screenshots using pixel-difference metrics.
4. URL Agent — checks reachability and HTTP status for the supplied URL.
5. Judge Agent — applies a severity gate and returns PASS / FAIL / ESCALATE.
6. Master Orchestrator — runs the agents and combines their results.

> This is a hackathon MVP, not a production-grade autonomous AI system. The checks are rule-based. The Judge is deterministic, not an independent LLM. Do not connect it to production release controls without security, accuracy, and human-approval safeguards.

## Requirements
- Python 3.10+
- Internet connection for URL checks (optional; an unreachable URL is reported as a finding)

## Setup — Windows
1. Install Python from https://www.python.org/downloads/
2. Extract this ZIP.
3. Open the extracted folder in VS Code.
4. Open Terminal → New Terminal.
5. Run:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Setup — macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local address, usually http://localhost:8501. Open it in your browser.

## Run the sample scenario
Use the deliberately inconsistent sample data in `sample_data/demo_case.json`:
- Approved reference: 16GB RAM
- PDP text: 8GB RAM
- Missing required term: warranty
- Reference and staging screenshots: intentionally different

In the dashboard:
1. Use SKU `DEMO-LAPTOP-001`.
2. Enter `https://example.com` as the staging URL (or another URL you are permitted to test).
3. Copy `approved_reference` and `pdp_content` from `sample_data/demo_case.json` into the respective fields.
4. Set required terms to `warranty, support`.
5. Upload `screenshots/reference_pdp.png` as expected screenshot.
6. Upload `screenshots/staging_pdp.png` as staging screenshot.
7. Click **Run multi-agent quality review**.
8. Review the agent summary, findings and decision. Download the JSON report.

## Project structure

```text
ai_quality_command_centre_demo/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── sample_data/
│   └── demo_case.json
└── screenshots/
    ├── reference_pdp.png
    └── staging_pdp.png
```

## Next upgrades
1. Use Playwright to open a permitted staging page and extract text, links, and screenshots.
2. Replace simple string matching with structured product attributes from an approved source of truth.
3. Add an LLM per agent for reasoning, with strict JSON output schemas and evidence requirements.
4. Use LangGraph (or equivalent orchestration) for state, retries, parallel execution, and human approval checkpoints.
5. Add semantic visual checks and accessibility tests.
6. Integrate with JET/JIRA only through approved APIs and least-privilege credentials.

## Demo talking point
"The orchestrator delegates independent checks to specialist agents. Each finding must include evidence. A judge applies severity rules and recommends PASS, FAIL, or ESCALATE. The system supports human decision-making; it does not autonomously publish a page."
