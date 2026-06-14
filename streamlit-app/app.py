import streamlit as st
import helper

st.set_page_config(page_title="QuoraMatcher", page_icon="🔍", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0D0F14;
    color: #E8EAF0;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2.5rem 1.5rem 4rem; max-width: 720px; }

.hero {
    text-align: center;
    padding: 3rem 0 2.5rem;
}
.hero-badge {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #7C6AFF;
    background: rgba(124,106,255,0.12);
    border: 1px solid rgba(124,106,255,0.3);
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    margin-bottom: 1.2rem;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.6rem;
    font-weight: 700;
    line-height: 1.15;
    letter-spacing: -0.03em;
    color: #F0F2F8;
    margin: 0 0 0.75rem;
}
.hero-title span {
    background: linear-gradient(135deg, #7C6AFF 0%, #B06AFF 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    text-align: center;
    padding: 0 0 0 8rem;
    font-size: 0.95rem;
    color: #8890A8;
    max-width: 500px;
    margin: 0 auto;
    line-height: 1.7;
}

.stTextArea textarea {
    background: #0D0F14 !important;
    border: 1px solid #1E2130 !important;
    border-radius: 10px !important;
    color: #E8EAF0 !important;
    font-size: 0.95rem !important;
    font-family: 'Inter', sans-serif !important;
    padding: 0.85rem 1rem !important;
    resize: vertical !important;
}
.stTextArea textarea:focus {
    border-color: #7C6AFF !important;
    box-shadow: 0 0 0 3px rgba(124,106,255,0.15) !important;
    outline: none !important;
}
.vs-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin: 0.5rem 0 1.2rem;
}
.vs-line { flex: 1; height: 1px; background: #1E2130; }
.vs-pill {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #5A6080;
    background: #13151C;
    border: 1px solid #1E2130;
    border-radius: 99px;
    padding: 0.25rem 0.7rem;
}
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #7C6AFF 0%, #9B59FF 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    padding: 0.7rem 1.5rem !important;
    margin-top: 1rem !important;
    transition: opacity 0.2s, transform 0.15s !important;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
}

/* Result */
.result-banner {
    border-radius: 14px;
    padding: 2rem;
    margin: 1.8rem 0 1.2rem;
    text-align: center;
}
.result-banner.duplicate {
    background: rgba(108,92,231,0.12);
    border: 1px solid rgba(108,92,231,0.4);
}
.result-banner.not-duplicate {
    background: rgba(255,82,82,0.08);
    border: 1px solid rgba(255,82,82,0.3);
}
.result-icon { font-size: 2.8rem; margin-bottom: 0.5rem; }
.result-label {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    margin-bottom: 0.4rem;
}
.result-label.dup  { color: #A394FF; }
.result-label.ndup { color: #FF6B6B; }

/* Confidence meter */
.confidence-wrap {
    background: #13151C;
    border: 1px solid #1E2130;
    border-radius: 14px;
    padding: 1.5rem;
    margin-bottom: 1.2rem;
}
.conf-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 0.8rem;
}
.conf-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5A6080;
}
.conf-pct {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: #E8EAF0;
}
.conf-track {
    height: 8px;
    background: #1E2130;
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 0.6rem;
}
.conf-fill-dup  { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #7C6AFF, #B06AFF); }
.conf-fill-ndup { height: 100%; border-radius: 99px; background: linear-gradient(90deg, #FF6B6B, #FF9E6B); }
.conf-sub {
    font-size: 0.78rem;
    color: #5A6080;
}

/* Word overlap */
.overlap-wrap {
    background: #13151C;
    border: 1px solid #1E2130;
    border-radius: 14px;
    padding: 1.5rem;
}
.overlap-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 0.7rem;
}
.overlap-title {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5A6080;
}
.overlap-pct { font-size: 0.85rem; font-weight: 600; color: #7C6AFF; }
.overlap-track {
    height: 5px;
    background: #1E2130;
    border-radius: 99px;
    overflow: hidden;
    margin-bottom: 1rem;
}
.overlap-fill {
    height: 100%;
    background: linear-gradient(90deg, #7C6AFF, #B06AFF);
    border-radius: 99px;
}
.word-chips { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.word-chip {
    font-size: 0.75rem;
    font-weight: 500;
    color: #A394FF;
    background: rgba(124,106,255,0.1);
    border: 1px solid rgba(124,106,255,0.2);
    border-radius: 6px;
    padding: 0.2rem 0.6rem;
}
.no-words { font-size: 0.8rem; color: #5A6080; font-style: italic; }
</style>
""", unsafe_allow_html=True)

# Hero
st.markdown("""
<div class="hero">
    <div class="hero-badge">NLP · Duplicate Detection</div>
    <h1 class="hero-title">Are these questions <span>the same?</span></h1>
    <p class="hero-sub">Paste two Quora-style questions and get an instant
    similarity verdict with confidence score.</p>
</div>
""", unsafe_allow_html=True)

# Input card
st.markdown('<div class="input-card">', unsafe_allow_html=True)
st.markdown('<div class="input-label">Question 1</div>', unsafe_allow_html=True)
q1 = st.text_area("", placeholder="e.g. What is the best way to learn Python?",
                   key="q1", label_visibility="collapsed", height=90)
st.markdown("""
<div class="vs-row">
    <div class="vs-line"></div>
    <div class="vs-pill">VS</div>
    <div class="vs-line"></div>
</div>
""", unsafe_allow_html=True)
st.markdown('<div class="input-label">Question 2</div>', unsafe_allow_html=True)
q2 = st.text_area("", placeholder="e.g. How should a beginner start learning Python?",
                   key="q2", label_visibility="collapsed", height=90)
run = st.button("Analyse questions →")
st.markdown('</div>', unsafe_allow_html=True)

# Results
if run:
    if not q1.strip() or not q2.strip():
        st.warning("Please enter both questions before analysing.")
    else:
        with st.spinner("Analysing…"):
            res = helper.predict(q1, q2)

        prob     = res["prob"]
        is_dup   = res["is_duplicate"]
        overlap  = res["word_overlap"]
        words    = res["common_words"]

        # Result banner
        if is_dup:
            st.markdown(f"""
            <div class="result-banner duplicate">
                <div class="result-icon">🔗</div>
                <div class="result-label dup">Duplicate</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="result-banner not-duplicate">
                <div class="result-icon">↗️</div>
                <div class="result-label ndup">Not Duplicate</div>
            </div>""", unsafe_allow_html=True)

        # Confidence meter
        # Show confidence toward the predicted label (not raw duplicate prob)
        display_prob = prob if is_dup else (1 - prob)
        fill_class   = "conf-fill-dup" if is_dup else "conf-fill-ndup"
        sub_text     = (
            "The model is confident these ask the same thing."
            if is_dup and prob > 0.7
            else "The model is confident these are different questions."
            if not is_dup and prob < 0.3
            else "The questions are somewhat similar — borderline case."
        )

        st.markdown(f"""
        <div class="confidence-wrap">
            <div class="conf-header">
                <div class="conf-label">Confidence</div>
                <div class="conf-pct">{display_prob*100:.1f}%</div>
            </div>
            <div class="conf-track">
                <div class="{fill_class}" style="width:{display_prob*100:.1f}%"></div>
            </div>
            <div class="conf-sub">{sub_text}</div>
        </div>
        """, unsafe_allow_html=True)

        # Shared keywords
        chips = "".join(f'<span class="word-chip">{w}</span>' for w in words[:20]) \
                if words else '<span class="no-words">No meaningful words in common</span>'

        st.markdown(f"""
        <div class="overlap-wrap">
            <div class="overlap-header">
                <div class="overlap-title">Shared keywords</div>
                <div class="overlap-pct">{overlap*100:.0f}% vocabulary overlap</div>
            </div>
            <div class="overlap-track">
                <div class="overlap-fill" style="width:{overlap*100:.1f}%"></div>
            </div>
            <div class="word-chips">{chips}</div>
        </div>
        """, unsafe_allow_html=True)