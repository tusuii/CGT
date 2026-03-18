"""CGT Explorer — Combinatorial Game Theory Interactive Labs."""
import streamlit as st
import pathlib

st.set_page_config(
    page_title="CGT Explorer",
    page_icon="♟",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load CSS ───────────────────────────────────────────────────────────────
css_path = pathlib.Path(__file__).parent / "styles" / "theme.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

# ── Lab imports ────────────────────────────────────────────────────────────
from labs.lab_nim import render as render_nim
from labs.lab_game_adder import render as render_game_adder
from labs.lab_wythoff import render as render_wythoff
from labs.lab_hackenbush import render as render_hackenbush
from labs.lab_theory import render as render_theory


# ── Navigation ────────────────────────────────────────────────────────────
LABS = {
    "🏠 Overview":               "overview",
    "⚡ Nim & Sprague-Grundy":   "nim",
    "🌳 Game Adder":             "game_adder",
    "🌀 Wythoff's Game":         "wythoff",
    "🔴🔵 Hackenbush":           "hackenbush",
    "📐 Theory Reference":       "theory",
}

LAB_DESCRIPTIONS = {
    "nim":        "Nim heaps · XOR · MEX table · misère · play vs. computer",
    "game_adder": "Game sum · outcome classes · partizan game trees",
    "wythoff":    "Golden ratio · P/N grid · Beatty sequences · play vs. computer",
    "hackenbush": "Sign expansion · surreal numbers · {L|R} notation · tree",
    "theory":     "Theorems · proofs · nim-value tables · further reading",
}

with st.sidebar:
    st.markdown(
        '<div style="font-family:\'IBM Plex Mono\',monospace;">'
        '<div style="color:#00e5ff;font-size:1.1rem;font-weight:700;letter-spacing:0.05em;">♟ CGT EXPLORER</div>'
        '<div style="color:#4a5568;font-size:0.7rem;margin-top:2px;letter-spacing:0.08em;">'
        'COMBINATORIAL GAME THEORY</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown('<p class="nav-label">Laboratories</p>', unsafe_allow_html=True)
    selected_lab = st.radio(
        "Lab",
        list(LABS.keys()),
        label_visibility="collapsed",
        key="active_lab",
    )

    st.markdown("---")
    st.markdown(
        '<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.7rem;color:#4a5568;">'
        'Nim · Sprague-Grundy · Wythoff<br>Hackenbush · Surreal Numbers<br><br>'
        'Built with Streamlit + Plotly'
        '</div>',
        unsafe_allow_html=True,
    )


# ── Overview page ─────────────────────────────────────────────────────────
def _render_overview():
    st.markdown(
        '<div style="font-family:\'IBM Plex Mono\',monospace;">'
        '<h1 style="color:#00e5ff;font-size:2rem;letter-spacing:-0.02em;margin-bottom:0;">♟ CGT Explorer</h1>'
        '<p style="color:#4a5568;font-size:0.9rem;margin-top:4px;">'
        'Combinatorial Game Theory — interactive laboratories'
        '</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="theorem-card" style="margin:1.5rem 0;">'
        "Combinatorial Game Theory studies two-player games of perfect information "
        "with no chance — Nim, Go endgames, chess endgames, and hundreds of invented games. "
        "The surprise: seemingly unrelated games share deep mathematical structure. "
        "XOR, the golden ratio, and surreal numbers all <em>emerge</em> from the logic of play itself."
        "</div>",
        unsafe_allow_html=True,
    )

    # Lab cards
    lab_data = [
        ("⚡", "Nim & Sprague-Grundy", "nim",
         "Why does XOR determine the winner? Build heaps, watch binary columns, find the winning move.",
         "#00e5ff"),
        ("🌳", "Combinatorial Game Adder", "game_adder",
         "Add two games together. Watch outcome classes combine. See the parallel-play tree.",
         "#ffab00"),
        ("🌀", "Wythoff's Game", "wythoff",
         "Two piles, two rules, one irrational number. The golden ratio hides in every losing position.",
         "#00e5ff"),
        ("🔴🔵", "Hackenbush Strings", "hackenbush",
         "Draw colored edges on a ground line. Each string is a surreal number. You invented {L|R} notation.",
         "#ff1744"),
    ]

    cols = st.columns(2)
    for i, (icon, title, key, desc, color) in enumerate(lab_data):
        with cols[i % 2]:
            st.markdown(
                f'<div class="lab-panel" style="border-top-color:{color};cursor:pointer;">'
                f'<div style="font-size:1.8rem;margin-bottom:6px;">{icon}</div>'
                f'<div style="font-family:\'IBM Plex Mono\',monospace;font-weight:700;'
                f'color:{color};font-size:0.9rem;letter-spacing:0.05em;margin-bottom:8px;">'
                f'{title.upper()}</div>'
                f'<div style="font-family:\'Libre Baskerville\',serif;font-size:0.85rem;'
                f'line-height:1.6;color:#cdd9e5;">{desc}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # Core insight cards
    st.markdown(
        '<p style="font-family:\'IBM Plex Mono\',monospace;font-size:0.75rem;'
        'color:#4a5568;letter-spacing:0.1em;text-transform:uppercase;">'
        'Core Insights</p>',
        unsafe_allow_html=True,
    )

    insights = [
        ("Nim", "XOR works because nim-addition is the only operation making equal heaps sum to 0."),
        ("Game Sum", "In the sum, the losing player will always be forced to make the last move."),
        ("Wythoff", "The golden ratio is the unique irrational that, with its square, perfectly partitions ℕ."),
        ("Hackenbush", "Sign expansions ARE the binary tree search path — you invented surreal numbers."),
    ]

    for lab_name, insight in insights:
        st.markdown(
            f'<div class="insight-card">'
            f'<b style="font-family:\'IBM Plex Mono\',monospace;">{lab_name}:</b> '
            f'<span style="font-style:italic;">{insight}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


# ── Render active lab ──────────────────────────────────────────────────────
lab_key = LABS[selected_lab]

if lab_key == "overview":
    _render_overview()
elif lab_key == "nim":
    render_nim()
elif lab_key == "game_adder":
    render_game_adder()
elif lab_key == "wythoff":
    render_wythoff()
elif lab_key == "hackenbush":
    render_hackenbush()
elif lab_key == "theory":
    render_theory()
