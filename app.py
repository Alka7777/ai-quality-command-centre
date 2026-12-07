import json
from datetime import datetime
from io import BytesIO

import pandas as pd
import requests
import streamlit as st
from PIL import Image, ImageChops, ImageStat

st.set_page_config(page_title="AI Quality Command Centre", page_icon="🤖", layout="wide")

st.title("🤖 AI Quality Command Centre")
st.caption("Hackathon MVP | Multi-agent product detail page quality reviewer")
st.info("Demo environment: use fictional product data and URLs. This prototype does not connect to Dell production systems.")

with st.sidebar:
    st.header("Review configuration")
    st.write("**Agents enabled**")
    st.write("✓ Product Data Agent")
    st.write("✓ Content Agent")
    st.write("✓ Visual Agent")
    st.write("✓ URL Agent")
    st.write("✓ Independent Judge Agent")
    st.divider()
    st.caption("Prototype v1.0 • Rule-based checks; LLM and enterprise integrations are future extensions.")

st.header("1. Submit a PDP for review")
left, right = st.columns(2)
with left:
    sku = st.text_input("Product SKU", "DEMO-LAPTOP-001")
    page_url = st.text_input("Staging PDP URL", "https://example.com")
    approved = st.text_area(
        "Approved product reference",
        "Processor: Intel Core i7\nRAM: 16GB\nStorage: 512GB SSD\nDisplay: 15.6 inch"
    )
with right:
    page_content = st.text_area(
        "PDP content (paste extracted page text)",
        "Meet the DemoBook laptop with Intel Core i7 processor, 8GB RAM, 512GB SSD and a 15.6 inch display."
    )
    required_terms = st.text_input("Required content terms (comma separated)", "warranty, support")

st.header("2. Visual review")
c1, c2 = st.columns(2)
with c1:
    expected_file = st.file_uploader("Expected/reference screenshot", type=["png", "jpg", "jpeg"])
with c2:
    actual_file = st.file_uploader("Staging screenshot", type=["png", "jpg", "jpeg"])

def product_data_agent(reference, content):
    findings = []
    ref, page = reference.lower(), content.lower()
    # Simple demo rules. Expand with structured product attributes for production use.
    checks = {
        "processor": ["intel core i7", "intel core i5", "amd ryzen"],
        "ram": ["16gb", "8gb", "32gb"],
        "storage": ["512gb ssd", "1tb ssd", "256gb ssd"],
        "display": ["15.6 inch", "14 inch", "16 inch"],
    }
    for field, candidates in checks.items():
        expected = next((x for x in candidates if x in ref), None)
        if expected and expected not in page:
            findings.append({
                "agent": "Product Data Agent", "severity": "Critical",
                "issue": f"{field.title()} specification mismatch or missing",
                "evidence": f"Approved reference contains '{expected}', but PDP text does not."
            })
    return findings

def content_agent(content, required):
    findings = []
    clean = content.strip()
    low = clean.lower()
    if not clean:
        findings.append({"agent":"Content Agent","severity":"High","issue":"PDP content is empty","evidence":"No page text was supplied."})
    for marker in ["lorem ipsum", "placeholder", "tbd", "insert text here"]:
        if marker in low:
            findings.append({"agent":"Content Agent","severity":"High","issue":"Placeholder content detected","evidence":f"Found placeholder phrase: '{marker}'."})
    for term in [x.strip().lower() for x in required.split(",") if x.strip()]:
        if term not in low:
            findings.append({"agent":"Content Agent","severity":"Medium","issue":f"Required content term missing: {term}","evidence":f"Required term '{term}' was not found in supplied PDP text."})
    return findings

def visual_agent(expected_file, actual_file):
    findings = []
    metrics = None
    if expected_file is None or actual_file is None:
        return findings, metrics
    im1 = Image.open(expected_file).convert("RGB")
    im2 = Image.open(actual_file).convert("RGB")
    if im1.size != im2.size:
        findings.append({"agent":"Visual Agent","severity":"Medium","issue":"Screenshot dimensions differ","evidence":f"Reference: {im1.size}; staging: {im2.size}."})
        im2 = im2.resize(im1.size)
    diff = ImageChops.difference(im1, im2)
    mean_diff = sum(ImageStat.Stat(diff).mean) / 3
    pct = mean_diff / 255 * 100
    metrics = {"mean_pixel_difference_pct": round(pct, 2), "reference_size": im1.size}
    if pct > 2:
        severity = "High" if pct > 12 else "Medium"
        findings.append({"agent":"Visual Agent","severity":severity,"issue":"Visual difference detected","evidence":f"Mean normalized pixel difference: {pct:.2f}% (demo threshold: 2%)."})
    return findings, metrics

def url_agent(url):
    findings = []
    if not url.strip():
        return [{"agent":"URL Agent","severity":"High","issue":"Staging URL missing","evidence":"No URL was supplied."}]
    try:
        response = requests.get(url, timeout=8, allow_redirects=True, headers={"User-Agent":"Mozilla/5.0"})
        if response.status_code >= 400:
            findings.append({"agent":"URL Agent","severity":"High","issue":"Staging URL returned an HTTP error","evidence":f"HTTP {response.status_code}; final URL: {response.url}"})
        elif response.url != url:
            findings.append({"agent":"URL Agent","severity":"Low","issue":"URL redirected","evidence":f"Final destination: {response.url}"})
    except requests.RequestException as exc:
        findings.append({"agent":"URL Agent","severity":"High","issue":"URL could not be reached","evidence":str(exc)[:220]})
    return findings

def judge_agent(findings):
    # Judge MVP: deterministic severity gate; production judge should independently verify evidence.
    critical = sum(x["severity"] == "Critical" for x in findings)
    high = sum(x["severity"] == "High" for x in findings)
    medium = sum(x["severity"] == "Medium" for x in findings)
    if critical or high:
        decision = "FAIL"
    elif medium:
        decision = "ESCALATE"
    else:
        decision = "PASS"
    return decision, {"Critical":critical, "High":high, "Medium":medium, "Low":sum(x["severity"]=="Low" for x in findings)}

if st.button("🚀 Run multi-agent quality review", type="primary", use_container_width=True):
    findings = []
    with st.status("Orchestrator running specialist agents…", expanded=True) as status:
        st.write("Running Product Data Agent")
        findings += product_data_agent(approved, page_content)
        st.write("Running Content Agent")
        findings += content_agent(page_content, required_terms)
        st.write("Running Visual Agent")
        visual_findings, visual_metrics = visual_agent(expected_file, actual_file)
        findings += visual_findings
        st.write("Running URL Agent")
        findings += url_agent(page_url)
        st.write("Judge Agent validating findings and assigning decision")
        decision, counts = judge_agent(findings)
        status.update(label="Review complete", state="complete", expanded=False)

    st.header("3. Quality decision")
    a, b, c = st.columns(3)
    a.metric("Total findings", len(findings))
    b.metric("Critical + High", counts["Critical"] + counts["High"])
    c.metric("Decision", decision)
    if decision == "PASS":
        st.success("PASS — no Critical, High or Medium findings from the configured checks.")
    elif decision == "ESCALATE":
        st.warning("ESCALATE — medium-severity findings require human review.")
    else:
        st.error("FAIL — critical or high-severity findings detected. Do not treat this as release approval.")

    st.subheader("Agent summary")
    agent_names = ["Product Data Agent", "Content Agent", "Visual Agent", "URL Agent"]
    summary = [{"Agent":name, "Findings":sum(f["agent"]==name for f in findings)} for name in agent_names]
    st.dataframe(pd.DataFrame(summary), hide_index=True, use_container_width=True)

    if visual_metrics:
        st.subheader("Visual comparison metric")
        st.json(visual_metrics)

    st.subheader("Evidence-backed findings")
    if findings:
        st.dataframe(pd.DataFrame(findings), hide_index=True, use_container_width=True)
    else:
        st.success("No findings from the checks that were run.")

    report = {
        "review_id": f"DEMO-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "sku": sku,
        "staging_url": page_url,
        "decision": decision,
        "severity_counts": counts,
        "findings": findings,
        "visual_metrics": visual_metrics,
        "limitations": [
            "Rule-based demo; not an autonomous production AI system.",
            "URL Agent checks only the supplied URL, not every link on the page.",
            "Visual Agent uses pixel difference and does not understand semantic layout.",
            "Product checks use simple text matching; validate against structured source-of-truth data."
        ]
    }
    st.download_button(
        "⬇ Download review report (JSON)",
        data=json.dumps(report, indent=2),
        file_name=f"{sku}_quality_report.json",
        mime="application/json",
        use_container_width=True
    )

st.divider()
st.caption("Safety note: The output is a decision-support demo. A human reviewer must approve release decisions.")
