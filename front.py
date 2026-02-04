import streamlit as st
import tempfile
from app import process_pdf_and_generate_mcqs

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="PDF MCQ Generator",
    layout="centered"
)

# -----------------------------
# UI
# -----------------------------
st.title("📘 PDF MCQ Generator")
st.write("Upload your PDF. MCQs with answers & explanations will be generated automatically.")

uploaded_file = st.file_uploader(
    "📂 Insert your PDF",
    type=["pdf"]
)

# -----------------------------
# Process PDF
# -----------------------------
if uploaded_file is not None:

    # Save uploaded PDF temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    # Backend processing
    with st.spinner("Processing your PDF..."):
        result = process_pdf_and_generate_mcqs(pdf_path)

    # Show result
    st.success("✅ MCQs Generated Successfully")
    st.markdown("### 📝 MCQs with Answers & Explanations")
    st.text(result)
