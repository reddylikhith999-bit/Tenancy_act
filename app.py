import streamlit as st
from rag import search_tenancy

st.set_page_config(
    page_title="Model Tenancy Act, 2021 Advisor",
    page_icon="⚖️",
    layout="wide",
)

st.markdown(
    """
    <style>
        .hero-card {
            padding: 1.15rem 1.35rem;
            border-radius: 14px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            background: linear-gradient(135deg, rgba(30, 58, 138, 0.28), rgba(15, 23, 42, 0.65));
            margin-bottom: 1rem;
        }
        .hero-title {
            font-size: 1.9rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.01em;
        }
        .hero-sub {
            margin: 0.35rem 0 0 0;
            opacity: 0.85;
            font-size: 0.96rem;
        }
        .kpi-strip {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.65rem;
            margin-bottom: 1rem;
        }
        .kpi-box {
            padding: 0.75rem 0.9rem;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            background: rgba(255, 255, 255, 0.03);
            font-size: 0.88rem;
        }
        .kpi-label {
            font-weight: 600;
            margin-bottom: 0.2rem;
        }
        .passage-card {
            padding: 0.85rem 1rem;
            border-left: 3px solid #60a5fa;
            border-radius: 8px;
            background: rgba(255, 255, 255, 0.03);
            margin-bottom: 0.75rem;
        }
        .passage-header {
            font-weight: 600;
            font-size: 0.9rem;
            margin-bottom: 0.35rem;
            color: #93c5fd;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">⚖️ Model Tenancy Act, 2021 Advisor</div>
        <p class="hero-sub">📜 Grounded statutory lookup · 🔍 Local Qdrant retrieval · 🛡️ Strict citation guardrails</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Quick statutory reference strip
st.markdown(
    """
    <div class="kpi-strip">
        <div class="kpi-box"><div class="kpi-label">🏠 Residential Cap</div>2 months' rent (Ch. III)</div>
        <div class="kpi-box"><div class="kpi-label">🏢 Commercial Cap</div>6 months' rent (Ch. III)</div>
        <div class="kpi-box"><div class="kpi-label">🛠️ Repairs Split</div>Part A landlord · Part B tenant</div>
        <div class="kpi-box"><div class="kpi-label">⏱️ Overstay Rent</div>2× first 2 mo · 4× after (Ch. V)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None

# Sidebar controls & sample queries
with st.sidebar:
    st.markdown("### ⚙️ Retrieval Settings")
    top_k = st.slider("Passages to retrieve (top_k)", min_value=1, max_value=8, value=4)
    if st.button("🧹 Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_query = None
        st.rerun()

    st.divider()
    st.markdown("### 💡 Try a Prompt")
    samples = [
        "What is the tenancy act",
        "Can a landlord demand 8 months' rent deposit for a 2BHK flat?",
        "Who pays for whitewashing walls vs. changing a tap washer?",
        "Lease ended 3 months ago and tenant refuses to leave—rent due?",
        "What does Section 999 say about sub-letting balconies?",
    ]
    for i, s in enumerate(samples):
        if st.button(f"▸ {s}", key=f"sample_{i}", use_container_width=True):
            st.session_state.pending_query = s
            st.rerun()


def _render_passages(passages: list[str]) -> None:
    for i, chunk in enumerate(passages, 1):
        icon = "📌" if i == 1 else "📄"
        st.markdown(
            f"""
            <div class="passage-card">
                <div class="passage-header">{icon} Passage {i} — Retrieved Excerpt</div>
                <div>{chunk}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("passages"):
            _render_passages(msg["passages"])

# Single chat box (also accepts sidebar sample clicks)
typed_query = st.chat_input(
    "Ask about the tenancy document (e.g., security deposit cap, repairs, Rent Court)..."
)
query = typed_query or st.session_state.pop("pending_query", None)

if query and query.strip():
    clean_query = query.strip()
    st.session_state.messages.append({"role": "user", "content": clean_query})
    with st.chat_message("user"):
        st.markdown(clean_query)

    with st.chat_message("assistant"):
        with st.spinner("🔎 Retrieving grounded passages from Qdrant..."):
            results = search_tenancy(clean_query, top_k=top_k)

        if not results:
            reply = "⚠️ No matching passages found. Run `uv run python build.py` first."
            st.markdown(reply)
            st.session_state.messages.append(
                {"role": "assistant", "content": reply, "passages": []}
            )
        else:
            reply = f"✅ Showing **{len(results)}** retrieved passage(s) for: *{clean_query}*"
            st.markdown(reply)
            _render_passages(results)
            st.session_state.messages.append(
                {"role": "assistant", "content": reply, "passages": results}
            )



