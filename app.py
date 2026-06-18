import streamlit as st
from dotenv import load_dotenv
import html

from utils.pdf_extractor import extract_text_from_pdf
from utils.claim_extractor import extract_claims
from utils.verifier import verify_claim

load_dotenv()

st.set_page_config(
    page_title="Fact Check Agent",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: #f6f8fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

.hero-box {
    background: linear-gradient(135deg, #0f172a, #1e3a8a, #2563eb);
    padding: 38px 35px;
    border-radius: 24px;
    color: white;
    margin-bottom: 30px;
    box-shadow: 0 18px 45px rgba(15, 23, 42, 0.25);
}

.hero-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 10px;
    letter-spacing: -0.5px;
}

.hero-subtitle {
    font-size: 17px;
    opacity: 0.9;
    max-width: 750px;
    line-height: 1.6;
}

.section-card {
    background: white;
    padding: 25px;
    border-radius: 20px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
    margin-bottom: 24px;
}

.info-card {
    background: #f8fafc;
    padding: 20px;
    border-radius: 18px;
    border: 1px solid #e5e7eb;
}

.info-step {
    background: white;
    padding: 10px 14px;
    border-radius: 12px;
    margin-bottom: 10px;
    border: 1px solid #e5e7eb;
    font-size: 14px;
    color: #374151;
}

.mini-card {
    background: #ffffff;
    padding: 18px 20px;
    border-radius: 16px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.05);
    margin-bottom: 14px;
}

.claim-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: #2563eb;
    color: white;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    font-size: 13px;
    font-weight: 700;
    margin-right: 10px;
}

.claim-text {
    color: #111827;
    font-size: 15px;
    font-weight: 500;
}

.report-card {
    background: white;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
    margin-bottom: 22px;
}

.report-title {
    font-size: 14px;
    color: #6b7280;
    margin-bottom: 8px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}

.report-claim {
    font-size: 17px;
    font-weight: 700;
    color: #111827;
    margin-bottom: 16px;
    line-height: 1.5;
}

.verified-badge {
    display: inline-block;
    background: #dcfce7;
    color: #166534;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 14px;
}

.inaccurate-badge {
    display: inline-block;
    background: #fef3c7;
    color: #92400e;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 14px;
}

.error-badge {
    display: inline-block;
    background: #fee2e2;
    color: #991b1b;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 14px;
    font-weight: 700;
    margin-bottom: 14px;
}

.explanation-box {
    background: #f9fafb;
    border-left: 4px solid #2563eb;
    padding: 14px 16px;
    border-radius: 10px;
    color: #374151;
    line-height: 1.6;
    margin-top: 10px;
    font-size: 15px;
}

.source-box {
    background: #eff6ff;
    padding: 13px 15px;
    border-radius: 10px;
    color: #1d4ed8;
    margin-top: 12px;
    font-size: 14px;
    word-break: break-word;
}

.upload-success {
    background: #ecfdf5;
    color: #065f46;
    padding: 14px 18px;
    border-radius: 14px;
    border: 1px solid #a7f3d0;
    font-weight: 600;
    margin-bottom: 18px;
}

div.stButton > button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    color: white;
    border: none;
    border-radius: 14px;
    padding: 13px 24px;
    font-weight: 700;
    font-size: 16px;
    box-shadow: 0 10px 25px rgba(37, 99, 235, 0.25);
    transition: 0.25s ease;
    width: 100%;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 32px rgba(37, 99, 235, 0.35);
    color: white;
}

.stFileUploader {
    background: white;
    border-radius: 18px;
    padding: 18px;
    border: 1px dashed #93c5fd;
}

h2, h3 {
    color: #111827;
}

hr {
    margin-top: 20px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HERO SECTION ----------------
st.markdown("""
<div class="hero-box">
    <div class="hero-title">🕵️ Fact Check Agent</div>
    <div class="hero-subtitle">
        Upload a PDF, extract factual claims, and verify them using live web search.
        Get a clean verification report with status, explanation, and source.
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- UPLOAD SECTION ----------------
st.markdown('<div class="section-card">', unsafe_allow_html=True)

left_col, right_col = st.columns([2, 1])

with left_col:
    st.subheader("📄 Upload Your PDF")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

with right_col:
    st.markdown("""
<div class="info-card">
    <h3 style="margin-top:0;">How it works</h3>
    <div class="info-step">1. Upload PDF</div>
    <div class="info-step">2. Extract claims</div>
    <div class="info-step">3. Verify facts</div>
    <div class="info-step">4. View report</div>
</div>
""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- MAIN LOGIC SAME ----------------
if uploaded_file:
    st.markdown(
        '<div class="upload-success">✅ PDF uploaded successfully</div>',
        unsafe_allow_html=True
    )

    text = extract_text_from_pdf(uploaded_file)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("📝 Extracted Text")

    with st.expander("Show Text"):
        st.write(text[:5000])

    st.markdown('</div>', unsafe_allow_html=True)

    if st.button("🚀 Start Fact Checking"):
        claims = extract_claims(text)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("🔍 Claims Found")

        if not claims:
            st.warning("No factual claims found.")
        else:
            for i, claim in enumerate(claims, start=1):
                claim_safe = html.escape(str(claim))

                claim_card = (
                    f'<div class="mini-card">'
                    f'<span class="claim-number">{i}</span>'
                    f'<span class="claim-text">{claim_safe}</span>'
                    f'</div>'
                )

                st.markdown(claim_card, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        if claims:
            st.subheader("📊 Verification Report")

            for claim in claims:
                with st.spinner(f"Verifying: {claim}"):
                    result = verify_claim(claim)

                claim_safe = html.escape(str(claim))
                explanation_safe = html.escape(str(result["explanation"]))

                if result["status"] == "Verified":
                    status_badge = f'<div class="verified-badge">✅ Status: {result["status"]}</div>'
                elif result["status"] == "Inaccurate":
                    status_badge = f'<div class="inaccurate-badge">⚠️ Status: {result["status"]}</div>'
                else:
                    status_badge = f'<div class="error-badge">❌ Status: {result["status"]}</div>'

                source_html = ""
                if result["source"]:
                    source_safe = html.escape(str(result["source"]))
                    source_html = f'<div class="source-box"><b>Source:</b> {source_safe}</div>'

                report_card = (
                    f'<div class="report-card">'
                    f'<div class="report-title">Claim</div>'
                    f'<div class="report-claim">{claim_safe}</div>'
                    f'{status_badge}'
                    f'<div class="explanation-box">'
                    f'<b>Explanation:</b><br>'
                    f'{explanation_safe}'
                    f'</div>'
                    f'{source_html}'
                    f'</div>'
                )

                st.markdown(report_card, unsafe_allow_html=True)