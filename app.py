import streamlit as st
import requests
from collections import Counter
from database import init_db, save_feedbacks_bulk, get_all_feedbacks

# ─── Page Config ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Feedback Analyzer",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #1a1a3e 40%, #24243e 100%);
    }
    .block-container {
        padding-top: 2rem;
        max-width: 780px;
    }

    /* ── Header ── */
    .app-header {
        text-align: center;
        padding: 2.5rem 1rem 1.5rem;
    }
    .app-header h1 {
        background: linear-gradient(90deg, #a78bfa, #38bdf8, #34d399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -1px;
        margin-bottom: .25rem;
    }
    .app-header p {
        color: #94a3b8;
        font-size: 1.05rem;
        font-weight: 300;
    }

    /* ── Glass Card ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 2rem;
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        margin-bottom: 1.5rem;
        transition: border-color .3s ease;
    }
    .glass-card:hover {
        border-color: rgba(167, 139, 250, 0.25);
    }

    /* ── Summary Grid ── */
    .summary-grid {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr 1fr;
        gap: .85rem;
        margin-bottom: 1rem;
    }
    .summary-stat {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1.25rem .75rem;
        text-align: center;
        transition: transform .25s ease, box-shadow .25s ease;
    }
    .summary-stat:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.3);
    }
    .summary-stat .stat-icon {
        font-size: 1.6rem;
        margin-bottom: .3rem;
    }
    .summary-stat .stat-num {
        font-size: 1.8rem;
        font-weight: 800;
        color: #f1f5f9;
    }
    .summary-stat .stat-label {
        font-size: .65rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #64748b;
        margin-top: .15rem;
    }
    .stat-positive .stat-num { color: #34d399; }
    .stat-negative .stat-num { color: #f87171; }
    .stat-neutral  .stat-num { color: #fbbf24; }
    .stat-score    .stat-num { color: #38bdf8; }

    /* ── Top Themes Bar ── */
    .themes-bar {
        display: flex;
        gap: .5rem;
        flex-wrap: wrap;
        margin-top: .5rem;
    }
    .theme-chip {
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(99,102,241,0.2);
        color: #a5b4fc;
        font-size: .75rem;
        font-weight: 600;
        padding: .3rem .7rem;
        border-radius: 999px;
        letter-spacing: .3px;
        transition: background .2s ease;
    }
    .theme-chip:hover {
        background: rgba(99,102,241,0.22);
    }
    .themes-label {
        color: #64748b;
        font-size: .7rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: .4rem;
    }

    /* ── Result Metrics ── */
    .result-grid {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 1rem;
        margin-top: 1rem;
    }
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1.5rem 1rem;
        text-align: center;
        transition: transform .25s ease, box-shadow .25s ease;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    }
    .metric-icon {
        font-size: 1.8rem;
        margin-bottom: .4rem;
    }
    .metric-label {
        font-size: .7rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #64748b;
        margin-bottom: .35rem;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #f1f5f9;
    }

    /* Label-specific colors */
    .label-positive .metric-value { color: #34d399; }
    .label-negative .metric-value { color: #f87171; }
    .label-neutral  .metric-value { color: #fbbf24; }
    .label-positive { border-color: rgba(52,211,153,0.25); }
    .label-negative { border-color: rgba(248,113,113,0.25); }
    .label-neutral  { border-color: rgba(251,191,36,0.25); }

    /* ── Score Ring ── */
    .score-ring {
        width: 72px;
        height: 72px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto .6rem;
        font-size: 1.6rem;
        font-weight: 800;
        color: #f1f5f9;
    }

    /* ── Review Result Row ── */
    .review-result-row {
        display: flex;
        align-items: center;
        gap: .75rem;
        padding: .85rem 1rem;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
        margin-bottom: .5rem;
        transition: background .2s ease;
    }
    .review-result-row:hover {
        background: rgba(255,255,255,0.06);
    }
    .review-num {
        background: rgba(99,102,241,0.15);
        color: #a5b4fc;
        font-size: .7rem;
        font-weight: 700;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .review-text-col {
        flex: 1;
        color: #94a3b8;
        font-size: .85rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .review-badge {
        font-size: .65rem;
        font-weight: 600;
        padding: .2rem .6rem;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: .5px;
        flex-shrink: 0;
    }
    .badge-positive { background: rgba(52,211,153,0.15); color: #34d399; }
    .badge-negative { background: rgba(248,113,113,0.15); color: #f87171; }
    .badge-neutral  { background: rgba(251,191,36,0.15); color: #fbbf24; }
    .review-score {
        color: #e2e8f0;
        font-weight: 700;
        font-size: .85rem;
        min-width: 1.2rem;
        text-align: center;
        flex-shrink: 0;
    }
    .review-theme {
        color: #64748b;
        font-size: .72rem;
        background: rgba(255,255,255,0.05);
        padding: .2rem .55rem;
        border-radius: 6px;
        flex-shrink: 0;
    }

    /* ── Section Title ── */
    .section-title {
        color: #cbd5e1;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: .75rem;
    }

    /* ── History Table ── */
    .history-section {
        margin-top: 2rem;
    }
    .history-section h3 {
        color: #cbd5e1;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: .75rem;
    }
    .history-row {
        display: flex;
        align-items: center;
        gap: .75rem;
        padding: .75rem 1rem;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
        margin-bottom: .5rem;
        transition: background .2s ease;
    }
    .history-row:hover {
        background: rgba(255,255,255,0.06);
    }
    .history-text {
        flex: 1;
        color: #94a3b8;
        font-size: .85rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .history-badge {
        font-size: .7rem;
        font-weight: 600;
        padding: .25rem .65rem;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: .5px;
    }
    .history-score {
        color: #e2e8f0;
        font-weight: 700;
        font-size: .85rem;
        min-width: 1.2rem;
        text-align: center;
    }
    .history-theme {
        color: #64748b;
        font-size: .75rem;
        background: rgba(255,255,255,0.05);
        padding: .2rem .55rem;
        border-radius: 6px;
    }

    /* ── Button Overrides ── */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed, #6366f1);
        color: white;
        border: none;
        border-radius: 10px;
        padding: .65rem 2rem;
        font-weight: 600;
        font-size: .95rem;
        letter-spacing: .3px;
        transition: all .3s ease;
        width: 100%;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #6d28d9, #4f46e5);
        box-shadow: 0 6px 24px rgba(99,102,241,0.35);
        transform: translateY(-1px);
    }
    .stButton > button:active {
        transform: translateY(0);
    }

    /* ── Save Button (green) ── */
    .save-btn > button {
        background: linear-gradient(135deg, #059669, #10b981) !important;
    }
    .save-btn > button:hover {
        background: linear-gradient(135deg, #047857, #059669) !important;
        box-shadow: 0 6px 24px rgba(16,185,129,0.35) !important;
    }

    /* ── Text Area ── */
    .stTextArea textarea {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: .95rem !important;
        padding: 1rem !important;
        transition: border-color .3s ease !important;
    }
    .stTextArea textarea:focus {
        border-color: rgba(99,102,241,0.5) !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
    }
    .stTextArea textarea::placeholder {
        color: #475569 !important;
    }

    /* ── Progress Bar ── */
    .progress-outer {
        background: rgba(255,255,255,0.06);
        border-radius: 999px;
        height: 6px;
        overflow: hidden;
        margin: .6rem 0 .2rem;
    }
    .progress-inner {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #7c3aed, #6366f1);
        transition: width .3s ease;
    }
    .progress-text {
        color: #64748b;
        font-size: .75rem;
        text-align: center;
    }

    /* ── Divider ── */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
        margin: 1.5rem 0;
    }

    /* ── Empty State ── */
    .empty-state {
        text-align: center;
        padding: 2.5rem 1rem;
        color: #475569;
    }
    .empty-state .icon {
        font-size: 2.5rem;
        margin-bottom: .5rem;
    }
    .empty-state p {
        font-size: .9rem;
    }

    /* ── Success Toast ── */
    .save-success {
        background: rgba(16,185,129,0.1);
        border: 1px solid rgba(16,185,129,0.3);
        border-radius: 10px;
        padding: .75rem 1.25rem;
        color: #34d399;
        font-weight: 500;
        font-size: .9rem;
        text-align: center;
        margin-top: .75rem;
    }

    /* ── Hide Streamlit Defaults ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
</style>
""", unsafe_allow_html=True)


# ─── Constants ──────────────────────────────────────────────────────
API_URL = "http://127.0.0.1:8000/analyze"

LABEL_EMOJI = {
    "positive": "😊",
    "negative": "😞",
    "neutral": "😐",
}

SCORE_GRADIENT = {
    1: "linear-gradient(135deg, #ef4444, #dc2626)",
    2: "linear-gradient(135deg, #f97316, #ea580c)",
    3: "linear-gradient(135deg, #eab308, #ca8a04)",
    4: "linear-gradient(135deg, #22c55e, #16a34a)",
    5: "linear-gradient(135deg, #06b6d4, #0891b2)",
}


# ─── Database Init ──────────────────────────────────────────────────
init_db()

# ─── Session State ──────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state.results = []       # Current batch analysis results (unsaved)
if "saved" not in st.session_state:
    st.session_state.saved = False       # Whether current batch has been saved


# ─── Header ─────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1>📊 Feedback Analyzer</h1>
    <p>AI-powered sentiment analysis for customer feedback</p>
</div>
""", unsafe_allow_html=True)


# ─── Input Section ──────────────────────────────────────────────────
st.markdown('<div class="glass-card">', unsafe_allow_html=True)

review_text = st.text_area(
    "Paste reviews below (one per line)",
    placeholder="Paste one or more reviews, each on its own line:\n\nThe product quality is amazing but delivery was slow.\nGreat customer support, very responsive team!\nTerrible experience, the item arrived broken.",
    height=160,
    label_visibility="collapsed",
)

analyze_clicked = st.button("✨  Analyze Feedback")

st.markdown('</div>', unsafe_allow_html=True)


# ─── Analysis Logic ─────────────────────────────────────────────────
if analyze_clicked:
    # Split by newlines and filter empty lines
    reviews = [line.strip() for line in review_text.strip().split("\n") if line.strip()]

    if not reviews:
        st.warning("⚠️ Please enter at least one review.")
    else:
        results = []
        errors = []

        # Progress container
        progress_placeholder = st.empty()
        status_placeholder = st.empty()

        for i, review in enumerate(reviews):
            # Update progress
            pct = int(((i) / len(reviews)) * 100)
            progress_placeholder.markdown(f"""
            <div class="progress-outer">
                <div class="progress-inner" style="width: {pct}%;"></div>
            </div>
            <div class="progress-text">Analyzing review {i + 1} of {len(reviews)}...</div>
            """, unsafe_allow_html=True)

            try:
                resp = requests.post(API_URL, json={"text": review}, timeout=30)
                resp.raise_for_status()
                data = resp.json()

                results.append({
                    "text": review,
                    "label": data.get("label", "neutral").lower(),
                    "score": data.get("score", 3),
                    "theme": data.get("theme", "general").lower(),
                })
            except requests.exceptions.ConnectionError:
                progress_placeholder.empty()
                status_placeholder.empty()
                st.error("🔌 Could not connect to the API. Make sure the FastAPI server is running on **http://127.0.0.1:8000**.")
                st.code("uvicorn api:app --reload", language="bash")
                st.stop()
            except requests.exceptions.Timeout:
                errors.append(f"Review {i+1}: Timed out")
            except Exception as e:
                errors.append(f"Review {i+1}: {e}")

        # Complete progress
        progress_placeholder.markdown("""
        <div class="progress-outer">
            <div class="progress-inner" style="width: 100%;"></div>
        </div>
        <div class="progress-text">✅ Analysis complete!</div>
        """, unsafe_allow_html=True)

        if errors:
            for err in errors:
                st.warning(f"⚠️ {err}")

        # Store in session state (not yet saved to DB)
        st.session_state.results = results
        st.session_state.saved = False

        # Clear progress after a moment
        import time
        time.sleep(1)
        progress_placeholder.empty()
        status_placeholder.empty()


# ─── Results Display ────────────────────────────────────────────────
if st.session_state.results:
    results = st.session_state.results

    # ─── Summary Section ────────────────────────────────────────────
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📈 Summary</div>', unsafe_allow_html=True)

    # Compute summary stats
    total = len(results)
    labels = [r["label"] for r in results]
    scores = [r["score"] for r in results]
    themes = [r["theme"] for r in results]

    count_pos = labels.count("positive")
    count_neg = labels.count("negative")
    count_neu = labels.count("neutral")
    avg_score = round(sum(scores) / total, 1) if total else 0

    # Top themes
    theme_counts = Counter(themes).most_common(5)

    st.markdown(f"""
    <div class="summary-grid">
        <div class="summary-stat stat-positive">
            <div class="stat-icon">😊</div>
            <div class="stat-num">{count_pos}</div>
            <div class="stat-label">Positive</div>
        </div>
        <div class="summary-stat stat-negative">
            <div class="stat-icon">😞</div>
            <div class="stat-num">{count_neg}</div>
            <div class="stat-label">Negative</div>
        </div>
        <div class="summary-stat stat-neutral">
            <div class="stat-icon">😐</div>
            <div class="stat-num">{count_neu}</div>
            <div class="stat-label">Neutral</div>
        </div>
        <div class="summary-stat stat-score">
            <div class="stat-icon">⭐</div>
            <div class="stat-num">{avg_score}</div>
            <div class="stat-label">Avg Score</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Top themes chips
    if theme_counts:
        chips_html = "".join(
            f'<span class="theme-chip">{theme} ({count})</span>'
            for theme, count in theme_counts
        )
        st.markdown(f"""
        <div class="themes-label">🏷️ Top Themes</div>
        <div class="themes-bar">{chips_html}</div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ─── Individual Results ─────────────────────────────────────────
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">📋 Results ({total} review{"s" if total != 1 else ""})</div>', unsafe_allow_html=True)

    for i, entry in enumerate(results):
        badge_class = f"badge-{entry['label']}"
        truncated = entry["text"][:70] + ("..." if len(entry["text"]) > 70 else "")
        st.markdown(f"""
        <div class="review-result-row">
            <span class="review-num">{i + 1}</span>
            <span class="review-text-col">{truncated}</span>
            <span class="review-badge {badge_class}">{entry['label']}</span>
            <span class="review-score">⭐ {entry['score']}</span>
            <span class="review-theme">{entry['theme']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ─── Save Report Button ─────────────────────────────────────────
    if not st.session_state.saved:
        st.markdown('<div class="save-btn">', unsafe_allow_html=True)
        if st.button("💾  Save Report"):
            save_feedbacks_bulk(st.session_state.results)
            st.session_state.saved = True
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="save-success">
            ✅ Report saved to database successfully!
        </div>
        """, unsafe_allow_html=True)


# ─── Divider ────────────────────────────────────────────────────────
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


# ─── Saved History from DB ──────────────────────────────────────────
all_feedbacks = get_all_feedbacks()

if all_feedbacks:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="history-section">', unsafe_allow_html=True)
    st.markdown(f'<h3>📜 Saved Reports ({len(all_feedbacks)} entries)</h3>', unsafe_allow_html=True)

    for entry in all_feedbacks[:15]:  # Show up to 15 saved entries
        badge_class = f"badge-{entry['label']}"
        truncated = entry["text"][:80] + ("..." if len(entry["text"]) > 80 else "")
        st.markdown(f"""
        <div class="history-row">
            <span class="history-text">{truncated}</span>
            <span class="history-badge {badge_class}">{entry['label']}</span>
            <span class="history-score">⭐ {entry['score']}</span>
            <span class="history-theme">{entry['theme']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

else:
    if not st.session_state.results:
        st.markdown("""
        <div class="glass-card">
            <div class="empty-state">
                <div class="icon">💬</div>
                <p>Enter one or more reviews above (one per line) and hit <strong>Analyze</strong><br>
                to see sentiment, score, and theme insights powered by AI.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
