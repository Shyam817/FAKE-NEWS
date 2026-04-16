"""
app.py — Streamlit Fake News Detector
Run with:  streamlit run app.py
"""

import pickle
import re
import string
import time
import streamlit as st

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fake News Detector",
    page_icon="🔍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Mono:ital,wght@0,400;0,500;1,400&display=swap');

/* ── root ──────────────────────────────────────────────────────────── */
:root {
    --bg:        #0d0f14;
    --surface:   #161922;
    --border:    #2a2f3d;
    --accent:    #e8ff47;
    --accent2:   #ff4d6d;
    --text:      #e8eaf0;
    --muted:     #6b7280;
    --real:      #22d98e;
    --fake:      #ff4d6d;
}

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 780px; }

/* ── hero ───────────────────────────────────────────────────────────── */
.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
}
.hero .badge {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: .72rem;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--accent);
    border: 1px solid var(--accent);
    border-radius: 999px;
    padding: .2rem .9rem;
    margin-bottom: 1.4rem;
}
.hero h1 {
    font-size: clamp(2.2rem, 6vw, 3.8rem);
    font-weight: 800;
    line-height: 1.05;
    margin: 0 0 .8rem;
    letter-spacing: -.03em;
}
.hero h1 span { color: var(--accent); }
.hero p {
    color: var(--muted);
    font-size: 1rem;
    margin: 0;
    font-family: 'DM Mono', monospace;
}

/* ── card ───────────────────────────────────────────────────────────── */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem;
    margin: 1.5rem 0;
}

/* ── textarea override ──────────────────────────────────────────────── */
textarea {
    background: #1e2330 !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'DM Mono', monospace !important;
    font-size: .9rem !important;
    line-height: 1.65 !important;
    resize: vertical !important;
    caret-color: var(--accent) !important;
    transition: border-color .2s;
}
textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(232,255,71,.12) !important;
}

/* ── button ─────────────────────────────────────────────────────────── */
.stButton > button {
    width: 100%;
    background: var(--accent) !important;
    color: #0d0f14 !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    border: none !important;
    border-radius: 10px !important;
    padding: .85rem 1.5rem !important;
    cursor: pointer !important;
    letter-spacing: .04em !important;
    transition: transform .15s, box-shadow .15s !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(232,255,71,.25) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── result boxes ───────────────────────────────────────────────────── */
.result-box {
    border-radius: 14px;
    padding: 1.8rem 2rem;
    margin-top: 1.5rem;
    display: flex;
    align-items: center;
    gap: 1.4rem;
    animation: slideUp .4s ease;
}
.result-box.real {
    background: rgba(34,217,142,.08);
    border: 1.5px solid var(--real);
}
.result-box.fake {
    background: rgba(255,77,109,.08);
    border: 1.5px solid var(--fake);
}
.result-icon { font-size: 3rem; line-height: 1; }
.result-label {
    font-size: 1.9rem;
    font-weight: 800;
    letter-spacing: -.02em;
}
.result-label.real { color: var(--real); }
.result-label.fake { color: var(--fake); }
.result-sub {
    font-family: 'DM Mono', monospace;
    font-size: .82rem;
    color: var(--muted);
    margin-top: .3rem;
}

/* ── confidence bar ─────────────────────────────────────────────────── */
.conf-wrap { margin-top: 1.2rem; }
.conf-label {
    font-family: 'DM Mono', monospace;
    font-size: .78rem;
    color: var(--muted);
    margin-bottom: .4rem;
    display: flex;
    justify-content: space-between;
}
.conf-track {
    background: var(--border);
    border-radius: 999px;
    height: 8px;
    overflow: hidden;
}
.conf-fill {
    height: 100%;
    border-radius: 999px;
    transition: width .8s cubic-bezier(.16,1,.3,1);
}
.conf-fill.real { background: var(--real); }
.conf-fill.fake { background: var(--fake); }

/* ── stats row ──────────────────────────────────────────────────────── */
.stats-row {
    display: flex;
    gap: 1rem;
    margin-top: 1rem;
}
.stat-pill {
    flex: 1;
    background: #1e2330;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: .7rem 1rem;
    text-align: center;
}
.stat-pill .val {
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--accent);
}
.stat-pill .lbl {
    font-family: 'DM Mono', monospace;
    font-size: .7rem;
    color: var(--muted);
    margin-top: .15rem;
}

/* ── how-it-works ───────────────────────────────────────────────────── */
.how-list {
    list-style: none;
    padding: 0; margin: 0;
    display: flex;
    flex-direction: column;
    gap: .8rem;
}
.how-list li {
    display: flex;
    align-items: flex-start;
    gap: .8rem;
    font-family: 'DM Mono', monospace;
    font-size: .85rem;
    color: var(--muted);
}
.how-list li .num {
    min-width: 1.6rem;
    height: 1.6rem;
    border-radius: 50%;
    background: var(--border);
    color: var(--accent);
    font-weight: 700;
    font-size: .75rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

/* ── warning ────────────────────────────────────────────────────────── */
.warn-box {
    background: rgba(232,255,71,.06);
    border: 1px solid rgba(232,255,71,.25);
    border-radius: 10px;
    padding: .8rem 1.1rem;
    font-family: 'DM Mono', monospace;
    font-size: .82rem;
    color: var(--accent);
}

/* ── animations ─────────────────────────────────────────────────────── */
@keyframes slideUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: .4; }
}
.loading { animation: pulse 1.2s ease infinite; color: var(--muted); font-family: 'DM Mono', monospace; font-size: .88rem; }
</style>
""", unsafe_allow_html=True)


# ── Load model (cached) ───────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_artifacts():
    try:
        model      = pickle.load(open("model.pkl", "rb"))
        vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
        return model, vectorizer, None
    except FileNotFoundError as e:
        return None, None, str(e)

model, vectorizer, load_error = load_artifacts()


# ── Text cleaning ─────────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'<.*?>+', '', text)
    text = re.sub(r'[%s]' % re.escape(string.punctuation), '', text)
    text = re.sub(r'\n', ' ', text)
    text = re.sub(r'\w*\d\w*', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def word_count(text: str) -> int:
    return len(text.split())


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="badge">NLP · TF-IDF · Logistic Regression</div>
    <h1>Detect <span>Fake</span><br>News Instantly</h1>
    <p>Paste any article. Get a verdict in milliseconds.</p>
</div>
""", unsafe_allow_html=True)


# ── Model error guard ─────────────────────────────────────────────────────────
if load_error:
    st.markdown(f"""
    <div class="card">
        <div class="warn-box">
            ⚠️ Model files not found — run <code>python train_model.py</code> first to generate
            <code>model.pkl</code> and <code>vectorizer.pkl</code>.<br><br>
            Error: {load_error}
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()


# ── Input card ────────────────────────────────────────────────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)

user_input = st.text_area(
    label="News article text",
    placeholder="Paste the full article or headline here…",
    height=220,
    label_visibility="collapsed",
)

wc = word_count(user_input) if user_input.strip() else 0
col_wc, col_btn = st.columns([1, 2])
with col_wc:
    st.markdown(f"""
    <div style="font-family:'DM Mono',monospace;font-size:.78rem;color:var(--muted);padding-top:.5rem;">
        {wc} word{'s' if wc != 1 else ''}
    </div>""", unsafe_allow_html=True)
with col_btn:
    analyse = st.button("🔍  Analyse Article")

st.markdown('</div>', unsafe_allow_html=True)


# ── Analysis ──────────────────────────────────────────────────────────────────
if analyse:
    if not user_input.strip():
        st.markdown('<div class="warn-box">⚠️ Please paste some text before analysing.</div>', unsafe_allow_html=True)
    elif wc < 5:
        st.markdown('<div class="warn-box">⚠️ Too short — paste at least a full sentence for a reliable prediction.</div>', unsafe_allow_html=True)
    else:
        with st.spinner(""):
            time.sleep(0.4)   # small delay so the spinner is visible

        cleaned    = clean_text(user_input)
        vectorized = vectorizer.transform([cleaned])
        prediction = model.predict(vectorized)[0]
        proba      = model.predict_proba(vectorized)[0]   # [P(fake), P(real)]

        is_real      = prediction == 1
        conf         = float(proba[1] if is_real else proba[0])
        conf_pct     = int(conf * 100)
        result_class = "real" if is_real else "fake"
        label        = "Real News" if is_real else "Fake News"
        icon         = "✅" if is_real else "❌"
        sub          = (
            "The model finds this article credible based on its linguistic patterns."
            if is_real else
            "The model flags this article as potentially misleading or fabricated."
        )

        # Result box
        st.markdown(f"""
        <div class="result-box {result_class}">
            <div class="result-icon">{icon}</div>
            <div>
                <div class="result-label {result_class}">{label}</div>
                <div class="result-sub">{sub}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Confidence bar
        st.markdown(f"""
        <div class="conf-wrap">
            <div class="conf-label">
                <span>Confidence</span>
                <span>{conf_pct}%</span>
            </div>
            <div class="conf-track">
                <div class="conf-fill {result_class}" style="width:{conf_pct}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Stats pills
        fake_pct = int(proba[0] * 100)
        real_pct = int(proba[1] * 100)
        st.markdown(f"""
        <div class="stats-row">
            <div class="stat-pill">
                <div class="val">{real_pct}%</div>
                <div class="lbl">P(Real)</div>
            </div>
            <div class="stat-pill">
                <div class="val">{fake_pct}%</div>
                <div class="lbl">P(Fake)</div>
            </div>
            <div class="stat-pill">
                <div class="val">{wc}</div>
                <div class="lbl">Words</div>
            </div>
            <div class="stat-pill">
                <div class="val">{len(cleaned.split())}</div>
                <div class="lbl">After clean</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ── How it works ──────────────────────────────────────────────────────────────
with st.expander("How it works"):
    st.markdown("""
    <ul class="how-list">
        <li><span class="num">1</span>Your text is lowercased, stripped of URLs, HTML, punctuation, and numbers.</li>
        <li><span class="num">2</span>The cleaned text is converted into a TF-IDF feature vector (10k unigram + bigram features).</li>
        <li><span class="num">3</span>A Logistic Regression model (trained on ~44k real/fake articles) outputs a probability.</li>
        <li><span class="num">4</span>Confidence ≥ 50% in either class determines the final verdict.</li>
        <li><span class="num">5</span>⚠️ This is an ML model — always cross-check with trusted sources.</li>
    </ul>
    """, unsafe_allow_html=True)
