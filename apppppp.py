# ============================================================
# AI Document Fraud Detection System
# ============================================================

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import easyocr

# ------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------

st.set_page_config(
    page_title="AI Document Verification",
    page_icon="🛡️"
)

# ------------------------------------------------------------
# PROFESSIONAL DARK STYLE
# ------------------------------------------------------------

st.markdown("""
<style>

.stApp{
background:linear-gradient(135deg,#0f172a,#1e293b);
}

.title{
font-size:40px;
font-weight:700;
color:white;
text-align:center;
}

.subtitle{
text-align:center;
color:#cbd5f5;
margin-bottom:30px;
}

.card{
background:white;
padding:25px;
border-radius:12px;
margin-bottom:20px;
box-shadow:0 8px 20px rgba(0,0,0,0.25);
}

.report{
background:#e0edff;
padding:20px;
border-radius:10px;
}

</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------

st.markdown('<div class="title">🛡️ AI Document Verification System</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Upload or capture an ID document to analyze authenticity</div>', unsafe_allow_html=True)

# ------------------------------------------------------------
# LOAD OCR MODEL
# ------------------------------------------------------------

@st.cache_resource
def load_ocr():
    return easyocr.Reader(['en'])

reader = load_ocr()

# ------------------------------------------------------------
# STEP 1 : DOCUMENT INPUT
# ------------------------------------------------------------

st.markdown('<div class="card">', unsafe_allow_html=True)

st.subheader("Upload or Capture Document")

tab1, tab2 = st.tabs(["Upload Image", "Camera"])

uploaded_file = None
camera_image = None

with tab1:
    uploaded_file = st.file_uploader(
        "Upload ID image",
        type=["jpg","jpeg","png"]
    )

with tab2:
    camera_image = st.camera_input("Capture document")

image = None

if uploaded_file:
    image = Image.open(uploaded_file)

elif camera_image:
    image = Image.open(camera_image)

st.markdown('</div>', unsafe_allow_html=True)

# ------------------------------------------------------------
# PROCESS DOCUMENT
# ------------------------------------------------------------

if image is not None:

    image_np = np.array(image)

    # --------------------------------------------------------
    # DOCUMENT PREVIEW
    # --------------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("Document Preview")
    st.image(image, use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # METADATA ANALYSIS
    # ------------------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("Metadata Analysis")

    metadata = image.info

    if metadata:
        st.success("Metadata detected")
        metadata_flag = False
    else:
        st.warning("Metadata missing")
        metadata_flag = True

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # TAMPERING DETECTION
    # ------------------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("Tampering Detection")

    gray = cv2.cvtColor(image_np, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray,100,200)

    st.image(edges, caption="Edge Detection Result")

    edge_density = np.sum(edges)/edges.size

    if edge_density > 20:
        tamper_flag = True
        st.warning("Possible tampering detected")
    else:
        tamper_flag = False
        st.success("No strong tampering indicators")

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # OCR TEXT EXTRACTION
    # ------------------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("OCR Text Extraction")

    progress = st.progress(0)

    with st.spinner("Running OCR analysis..."):

        progress.progress(30)

        results = reader.readtext(image_np)

        progress.progress(80)

    progress.progress(100)

    extracted_text = []
    confidence_scores = []

    for detection in results:
        text = detection[1]
        conf = detection[2]

        extracted_text.append(text)
        confidence_scores.append(conf)

    avg_confidence = np.mean(confidence_scores) if confidence_scores else 0

    if extracted_text:
        st.text_area(
            "Detected Text",
            " ".join(extracted_text),
            height=180
        )

    st.metric("OCR Confidence", round(avg_confidence,2))

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # FRAUD RISK SCORING
    # ------------------------------------------------------------

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("Fraud Risk Score")

    risk_score = 0

    if metadata_flag:
        risk_score += 30

    if tamper_flag:
        risk_score += 40

    if avg_confidence < 0.7:
        risk_score += 30

    st.metric("Risk Score", risk_score)

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # FINAL DECISION
    # ------------------------------------------------------------

    if risk_score < 30:
        decision = "Likely Genuine"

    elif risk_score < 60:
        decision = "Moderate Risk"

    else:
        decision = "Suspicious Document"

    # --------------------------------------------------------
    # FINAL REPORT PANEL
    # ------------------------------------------------------------

    st.markdown('<div class="card report">', unsafe_allow_html=True)

    st.subheader("Final Fraud Detection Report")

    st.write("OCR Confidence:", round(avg_confidence,2))
    st.write("Metadata Missing:", metadata_flag)
    st.write("Tampering Detected:", tamper_flag)
    st.write("Fraud Risk Score:", risk_score)
    st.write("Decision:", decision)

    if decision == "Likely Genuine":
        st.success(decision)

    elif decision == "Moderate Risk":
        st.warning(decision)

    else:
        st.error(decision)

    st.markdown('</div>', unsafe_allow_html=True)

    # --------------------------------------------------------
    # STRUCTURED JSON REPORT
    # ------------------------------------------------------------

    report = {
        "ocr_confidence": float(avg_confidence),
        "metadata_missing": metadata_flag,
        "tampering_detected": tamper_flag,
        "fraud_risk_score": risk_score,
        "decision": decision
    }

    st.subheader("Structured Fraud Report (JSON)")
    st.json(report)