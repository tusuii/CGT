"""Lab 3 — Wythoff's Game."""
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import math
from core.wythoff import (
    is_wythoff_p_position, wythoff_p_positions,
    winning_moves_wythoff, beatty_sequence, phi_convergents,
    PHI, PHI2,
)

CYAN     = "#00e5ff"
AMBER    = "#ffab00"
GREEN    = "#00e676"
SURFACE  = "#0f1419"
SURFACE2 = "#161e27"
BORDER   = "#1e2d3d"
MUTED    = "#4a5568"
TEXT     = "#cdd9e5"


def render():
    st.markdown("## 🌀 Wythoff's Game")
    st.markdown(
        '<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
        "Two piles · remove from one or equal from both · last move wins</p>",
        unsafe_allow_html=True,
    )

    # ── Session state ─────────────────────────────────────────────────
    if "wythoff_a" not in st.session_state:
        st.session_state.wythoff_a = 7
    if "wythoff_b" not in st.session_state:
        st.session_state.wythoff_b = 12
    if "wythoff_grid_size" not in st.session_state:
        st.session_state.wythoff_grid_size = 20
    if "wythoff_play_active" not in st.session_state:
        st.session_state.wythoff_play_active = False
    if "wythoff_computer_turn" not in st.session_state:
        st.session_state.wythoff_computer_turn = False
    if "wythoff_game_over" not in st.session_state:
        st.session_state.wythoff_game_over = False
    if "wythoff_winner" not in st.session_state:
        st.session_state.wythoff_winner = ""
    if "wythoff_last_move" not in st.session_state:
        st.session_state.wythoff_last_move = ""

    a = st.session_state.wythoff_a
    b = st.session_state.wythoff_b
    grid_size = st.session_state.wythoff_grid_size

    # ── Controls ──────────────────────────────────────────────────────
    col_pile, col_grid = st.columns([2, 1])
    with col_pile:
        st.markdown('<p class="nav-label">Current Position</p>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            new_a = st.slider("Pile A", 0, 50, a, key="w_pile_a")
            st.session_state.wythoff_a = new_a
            a = new_a
        with c2:
            new_b = st.slider("Pile B", 0, 50, b, key="w_pile_b")
            st.session_state.wythoff_b = new_b
            b = new_b
    with col_grid:
        st.markdown('<p class="nav-label">Grid Size</p>', unsafe_allow_html=True)
        new_size = st.select_slider(
            "Grid size", options=[10, 15, 20, 30, 50, 75, 100],
            value=grid_size, label_visibility="collapsed",
        )
        st.session_state.wythoff_grid_size = new_size
        grid_size = new_size

    # ── Position analysis ─────────────────────────────────────────────
    st.markdown("---")
    col_pos, col_move = st.columns([1, 1])

    is_p = is_wythoff_p_position(a, b)
    with col_pos:
        if is_p:
            st.markdown(
                f'<div class="metric-box">'
                f'<div class="metric-label">Position ({a}, {b})</div>'
                f'<div class="metric-value" style="color:{CYAN};">P</div>'
                f'<div class="metric-label">Cold — you lose</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="metric-box">'
                f'<div class="metric-label">Position ({a}, {b})</div>'
                f'<div class="metric-value" style="color:{AMBER};">N</div>'
                f'<div class="metric-label">Hot — you win</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    with col_move:
        if not is_p:
            moves = winning_moves_wythoff(a, b)
            if moves:
                m = moves[0]
                ma, mb = min(m), max(m)
                da = a - ma
                db = b - mb
                if da > 0 and db == 0:
                    desc = f"Remove {da} from Pile A → ({ma}, {mb})"
                elif db > 0 and da == 0:
                    desc = f"Remove {db} from Pile B → ({ma}, {mb})"
                elif da == db:
                    desc = f"Remove {da} from each → ({ma}, {mb})"
                else:
                    desc = f"Move to ({ma}, {mb})"
                st.markdown(
                    f'<div class="theorem-card">'
                    f'<b>Winning move:</b><br>{desc}'
                    f'<br><small style="color:{MUTED};">Resulting position is P</small>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                f'<div class="theorem-card" style="border-left-color:{MUTED};">'
                f'No winning move — all moves lead to N-positions.'
                f'</div>',
                unsafe_allow_html=True,
            )

    # ── Grid visualization ────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="nav-label">P/N Position Grid</p>', unsafe_allow_html=True)
    _render_wythoff_grid(a, b, grid_size)

    # ── Golden ratio panel ────────────────────────────────────────────
    st.markdown("---")
    tab_phi, tab_beatty, tab_play = st.tabs(["φ Convergence", "Beatty Partition", "▶ Play Mode"])

    with tab_phi:
        _render_phi_convergence()
    with tab_beatty:
        _render_beatty_partition()
    with tab_play:
        _render_play_mode(a, b)

    # ── Why φ? ────────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("💡 Why does the golden ratio appear?", expanded=False):
        _render_why_phi()


def _render_wythoff_grid(a: int, b: int, size: int):
    # Build P-position indicator matrix
    z = np.zeros((size, size), dtype=float)
    p_positions = wythoff_p_positions(size - 1)
    p_set = set()
    for pa, pb in p_positions:
        if pa < size and pb < size:
            z[pa][pb] = 1.0
            z[pb][pa] = 1.0
            p_set.add((pa, pb))
            p_set.add((pb, pa))

    fig = go.Figure()

    # Heatmap: P=cyan, N=dark
    colorscale = [
        [0.0, SURFACE2],
        [0.5, SURFACE2],
        [0.5, "rgba(0,229,255,0.25)"],
        [1.0, "rgba(0,229,255,0.25)"],
    ]

    fig.add_trace(go.Heatmap(
        z=z,
        colorscale=colorscale,
        showscale=False,
        hovertemplate="(%{x}, %{y})<br>%{customdata}<extra></extra>",
        customdata=[["P" if (xi, yi) in p_set else "N"
                     for xi in range(size)] for yi in range(size)],
    ))

    # Current position marker
    fig.add_trace(go.Scatter(
        x=[b], y=[a],
        mode="markers",
        marker=dict(
            size=14,
            color=AMBER if not is_wythoff_p_position(a, b) else CYAN,
            symbol="star",
            line=dict(width=2, color="#fff"),
        ),
        name="Current",
        hovertemplate=f"({a}, {b}) — {'P' if is_wythoff_p_position(a, b) else 'N'}<extra></extra>",
    ))

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=420,
        margin=dict(l=40, r=10, t=30, b=40),
        xaxis=dict(
            title=dict(text="Pile B", font=dict(family="IBM Plex Mono", size=11, color=MUTED)),
            showgrid=True, gridcolor=BORDER, gridwidth=0.5,
            zeroline=False,
            tickfont=dict(family="IBM Plex Mono", size=9, color=MUTED),
        ),
        yaxis=dict(
            title=dict(text="Pile A", font=dict(family="IBM Plex Mono", size=11, color=MUTED)),
            showgrid=True, gridcolor=BORDER, gridwidth=0.5,
            zeroline=False,
            tickfont=dict(family="IBM Plex Mono", size=9, color=MUTED),
        ),
    )

    # Annotation
    fig.add_annotation(
        x=size * 0.02, y=size * 0.96,
        text="P-positions: cyan  |  N-positions: dark  |  ★ current",
        showarrow=False,
        font=dict(family="IBM Plex Mono", size=9, color=MUTED),
        xanchor="left",
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_phi_convergence():
    n_terms = 12
    convergents = phi_convergents(n_terms)
    ratios = [p / q for p, q in convergents]
    labels = [f"{p}/{q}" for p, q in convergents]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=list(range(1, n_terms + 1)),
        y=ratios,
        mode="lines+markers",
        line=dict(color=CYAN, width=2),
        marker=dict(size=7, color=CYAN),
        name="F(n+1)/F(n)",
        hovertemplate="%{text}<br>= %{y:.6f}<extra></extra>",
        text=labels,
    ))

    fig.add_hline(
        y=PHI,
        line=dict(color=AMBER, width=1.5, dash="dash"),
        annotation_text=f"φ = {PHI:.6f}",
        annotation_font=dict(family="IBM Plex Mono", size=10, color=AMBER),
    )

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=280,
        margin=dict(l=40, r=20, t=20, b=40),
        xaxis=dict(
            title=dict(text="n", font=dict(family="IBM Plex Mono", size=10, color=MUTED)),
            showgrid=True, gridcolor=BORDER,
            tickfont=dict(family="IBM Plex Mono", size=9, color=MUTED),
        ),
        yaxis=dict(
            title=dict(text="F(n+1)/F(n)", font=dict(family="IBM Plex Mono", size=10, color=MUTED)),
            showgrid=True, gridcolor=BORDER,
            tickfont=dict(family="IBM Plex Mono", size=9, color=MUTED),
        ),
        legend=dict(font=dict(family="IBM Plex Mono", size=9, color=MUTED), bgcolor=SURFACE2),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # Table of convergents
    df = pd.DataFrame({
        "n": range(1, n_terms + 1),
        "F(n)": [q for p, q in convergents],
        "F(n+1)": [p for p, q in convergents],
        "Ratio": [f"{p/q:.8f}" for p, q in convergents],
        "Error |r - φ|": [f"{abs(p/q - PHI):.2e}" for p, q in convergents],
    })
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown(
        f'<div class="insight-card">'
        f'a_k = ⌊kφ⌋ and b_k = ⌊kφ²⌋ are the Wythoff P-positions. '
        f'φ = {PHI:.10f}… is irrational, so a_k/k → φ but never equals it — '
        f'the P-position diagonals never repeat.'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_beatty_partition():
    n = 20
    seq_phi  = beatty_sequence(n, PHI)
    seq_phi2 = beatty_sequence(n, PHI2)

    all_nums = sorted(set(seq_phi) | set(seq_phi2))
    overlap = set(seq_phi) & set(seq_phi2)
    missing = set(range(1, max(all_nums) + 1)) - set(all_nums)

    fig = go.Figure()

    # φ sequence
    fig.add_trace(go.Scatter(
        x=seq_phi,
        y=[1] * len(seq_phi),
        mode="markers+text",
        marker=dict(size=20, color=CYAN, line=dict(width=1, color=SURFACE)),
        text=[str(v) for v in seq_phi],
        textfont=dict(family="IBM Plex Mono", size=8, color=SURFACE),
        textposition="middle center",
        name="⌊kφ⌋",
        hovertemplate="%{x}<extra>⌊kφ⌋</extra>",
    ))

    # φ² sequence
    fig.add_trace(go.Scatter(
        x=seq_phi2,
        y=[0] * len(seq_phi2),
        mode="markers+text",
        marker=dict(size=20, color=AMBER, line=dict(width=1, color=SURFACE)),
        text=[str(v) for v in seq_phi2],
        textfont=dict(family="IBM Plex Mono", size=8, color=SURFACE),
        textposition="middle center",
        name="⌊kφ²⌋",
        hovertemplate="%{x}<extra>⌊kφ²⌋</extra>",
    ))

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=200,
        margin=dict(l=10, r=10, t=20, b=40),
        xaxis=dict(
            title=dict(text="ℕ", font=dict(family="IBM Plex Mono", size=11, color=MUTED)),
            showgrid=False,
            tickfont=dict(family="IBM Plex Mono", size=9, color=MUTED),
            range=[0, max(all_nums) + 1],
        ),
        yaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=[-0.5, 1.5],
        ),
        legend=dict(
            font=dict(family="IBM Plex Mono", size=10, color=MUTED),
            bgcolor=SURFACE2, bordercolor=BORDER,
            x=0.02, y=1.1, orientation="h",
        ),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    cols = st.columns(3)
    with cols[0]:
        st.metric("⌊kφ⌋ count", len(seq_phi))
    with cols[1]:
        st.metric("⌊kφ²⌋ count", len(seq_phi2))
    with cols[2]:
        ok = len(overlap) == 0 and len(missing) == 0
        st.metric("Perfect partition?", "✓ YES" if ok else "✗ NO")

    st.markdown(
        '<div class="theorem-card">'
        "<b>Beatty's Theorem:</b> If r > 1 and s > 1 are irrational with 1/r + 1/s = 1, "
        "then the sequences ⌊nr⌋ and ⌊ns⌋ partition ℕ. "
        "Since 1/φ + 1/φ² = 1 (because φ² = φ+1), the two Wythoff sequences partition every natural number exactly once."
        "</div>",
        unsafe_allow_html=True,
    )


def _render_play_mode(a: int, b: int):
    if not st.session_state.wythoff_play_active:
        c1, c2 = st.columns([1, 2])
        with c1:
            if st.button("▶ Start Wythoff Game", use_container_width=True):
                st.session_state.wythoff_play_active = True
                st.session_state.wythoff_computer_turn = False
                st.session_state.wythoff_game_over = False
                st.session_state.wythoff_winner = ""
                st.session_state.wythoff_last_move = ""
                st.rerun()
        with c2:
            st.markdown(
                f'<p style="color:{MUTED};font-family:\'IBM Plex Mono\',monospace;font-size:0.8rem;">'
                f"Using current position ({a}, {b}). Computer plays optimally. You move first.</p>",
                unsafe_allow_html=True,
            )
        return

    if st.session_state.wythoff_game_over:
        st.markdown(
            f'<div class="theorem-card" style="border-left-color:{AMBER};">'
            f'<b>Game Over!</b> {st.session_state.wythoff_winner}'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button("🔄 New Game"):
            st.session_state.wythoff_play_active = False
            st.session_state.wythoff_game_over = False
            st.rerun()
        return

    pa = st.session_state.wythoff_a
    pb = st.session_state.wythoff_b

    if st.session_state.wythoff_last_move:
        st.markdown(
            f'<p style="color:{MUTED};font-family:\'IBM Plex Mono\',monospace;font-size:0.8rem;">'
            f"Last: {st.session_state.wythoff_last_move}</p>",
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<p style="font-family:\'IBM Plex Mono\',monospace;font-size:0.9rem;">'
        f'Current piles: <b style="color:{CYAN}">A={pa}</b>  <b style="color:{AMBER}">B={pb}</b>'
        f'</p>',
        unsafe_allow_html=True,
    )

    if pa == 0 and pb == 0:
        st.session_state.wythoff_winner = "No stones left — Computer wins!" if not st.session_state.wythoff_computer_turn else "No stones left — You win! 🎉"
        st.session_state.wythoff_game_over = True
        st.rerun()
        return

    if st.session_state.wythoff_computer_turn:
        moves = winning_moves_wythoff(pa, pb)
        if moves:
            target = moves[0]
            ta, tb = min(target), max(target)
        else:
            # No winning move — take 1 from largest pile
            if pa >= pb:
                ta, tb = pa - 1, pb
            else:
                ta, tb = pa, pb - 1
            ta = max(ta, 0)
            tb = max(tb, 0)

        desc = f"Computer: ({pa},{pb}) → ({ta},{tb})"
        st.session_state.wythoff_a = ta
        st.session_state.wythoff_b = tb
        st.session_state.wythoff_last_move = desc
        st.session_state.wythoff_computer_turn = False
        st.rerun()
    else:
        st.markdown(f'<p style="color:{CYAN};font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">Your turn:</p>', unsafe_allow_html=True)
        move_type = st.radio(
            "Move type",
            ["Remove from Pile A", "Remove from Pile B", "Remove equal from both"],
            horizontal=True,
            label_visibility="collapsed",
        )
        max_remove = {"Remove from Pile A": pa, "Remove from Pile B": pb,
                      "Remove equal from both": min(pa, pb)}[move_type]

        if max_remove > 0:
            n_remove = st.number_input("How many?", min_value=1, max_value=max_remove, value=1, key="w_remove")
            if st.button("Make Move", use_container_width=True):
                if move_type == "Remove from Pile A":
                    na, nb = pa - int(n_remove), pb
                elif move_type == "Remove from Pile B":
                    na, nb = pa, pb - int(n_remove)
                else:
                    na, nb = pa - int(n_remove), pb - int(n_remove)
                st.session_state.wythoff_a = na
                st.session_state.wythoff_b = nb
                st.session_state.wythoff_last_move = f"You: ({pa},{pb}) → ({na},{nb})"
                st.session_state.wythoff_computer_turn = True
                st.rerun()
        else:
            st.warning("No valid moves of this type.")

    if st.button("⏹ End Game"):
        st.session_state.wythoff_play_active = False
        st.rerun()


def _render_why_phi():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Wythoff's Theorem:</b> The P-positions of Wythoff's game are exactly "
        "(⌊kφ⌋, ⌊kφ²⌋) for k = 0, 1, 2, … where φ = (1+√5)/2."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Core intuition:</b> The golden ratio is the unique irrational number r > 1 "
        "such that r and r² together perfectly partition ℕ (Beatty's theorem). "
        "The P-positions of Wythoff need the same property — "
        "every natural number appears in exactly one pile of exactly one P-position. "
        "So φ is forced: it's the only number that works."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"**Key identities:** φ² = φ + 1,  1/φ + 1/φ² = 1,  φ = {PHI:.10f}…\n\n"
        "The P-position diagonals look irrational on the grid because they ARE irrational — "
        "no two P-positions share the same Pile A or Pile B value."
    )
