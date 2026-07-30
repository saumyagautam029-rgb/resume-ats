import streamlit as st
import PyPDF2
import re
from collections import Counter

st.title("Resume ATS Scanner")

# Upload resume
st.header("Upload Resume")
uploaded_file = st.file_uploader("Choose PDF", type="pdf")

# Job description
st.header("Job Description")
job_text = st.text_area("Paste job description here:", height=200)

def extract_text(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def clean_text(text):
    # Remove special characters, convert to lowercase
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    return text.lower()

def get_keywords(text):
    # Common stop words to remove
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'}
    
    words = clean_text(text).split()
    keywords = [w for w in words if len(w) > 2 and w not in stop_words]
    return set(keywords)

if uploaded_file and job_text:
    # Extract resume text
    resume_text = extract_text(uploaded_file)
    
    # Get keywords
    resume_keywords = get_keywords(resume_text)
    job_keywords = get_keywords(job_text)
    
    # Calculate match
    matched = resume_keywords & job_keywords
    missing = job_keywords - resume_keywords
    
    match_score = len(matched) / len(job_keywords) * 100 if job_keywords else 0
    
    # Display results
    st.header("Results")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Match Score", f"{match_score:.1f}%")
    col2.metric("Resume Keywords", len(resume_keywords))
    col3.metric("Job Keywords", len(job_keywords))
    
    # Progress bar
    st.progress(min(match_score / 100, 1.0))
    
    # Matched keywords
    st.subheader("Matched Keywords")
    st.write(", ".join(sorted(matched)) if matched else "None")
    
    # Missing keywords
    st.subheader("Missing Keywords (Add These)")
    st.write(", ".join(sorted(missing)) if missing else "None - Perfect Match!")
    
    # Raw text preview
    with st.expander("Preview Extracted Resume Text"):
        st.write(resume_text[:1000] + "..." if len(resume_text) > 1000 else resume_text)