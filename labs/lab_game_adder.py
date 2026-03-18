"""Lab 2 — Combinatorial Game Adder."""
import streamlit as st
import plotly.graph_objects as go
import networkx as nx
from core.game_tree import (
    GameNode, game_sum, collect_nodes_edges,
    PRESET_GAMES, make_zero, make_star,
)

CYAN     = "#00e5ff"
AMBER    = "#ffab00"
BLUE_E   = "#2979ff"
RED_E    = "#ff1744"
SURFACE  = "#0f1419"
SURFACE2 = "#161e27"
BORDER   = "#1e2d3d"
MUTED    = "#4a5568"
TEXT     = "#cdd9e5"

OUTCOME_COLORS = {
    "P": CYAN,
    "N": AMBER,
    "L": BLUE_E,
    "R": RED_E,
}


def render():
    st.markdown("## 🌳 Combinatorial Game Adder")
    st.markdown(
        '<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
        "Choose two games · sum them · see the outcome class change</p>",
        unsafe_allow_html=True,
    )

    # ── Game selection ─────────────────────────────────────────────────
    preset_names = list(PRESET_GAMES.keys())

    col_a, col_plus, col_b = st.columns([5, 1, 5])

    with col_a:
        st.markdown('<p class="nav-label">Game A</p>', unsafe_allow_html=True)
        game_a_name = st.selectbox(
            "Game A", preset_names,
            index=preset_names.index("*2") if "*2" in preset_names else 0,
            label_visibility="collapsed",
            key="game_a_select",
        )
        game_a = PRESET_GAMES[game_a_name]()

    with col_plus:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(
            f'<div style="text-align:center;font-family:\'IBM Plex Mono\',monospace;'
            f'font-size:2rem;color:{CYAN};">+</div>',
            unsafe_allow_html=True,
        )

    with col_b:
        st.markdown('<p class="nav-label">Game B</p>', unsafe_allow_html=True)
        game_b_name = st.selectbox(
            "Game B", preset_names,
            index=preset_names.index("*") if "*" in preset_names else 1,
            label_visibility="collapsed",
            key="game_b_select",
        )
        game_b = PRESET_GAMES[game_b_name]()

    # ── Compute sum ────────────────────────────────────────────────────
    game_s = game_sum(game_a, game_b)

    # ── Outcome display ─────────────────────────────────────────────────
    st.markdown("---")
    oc_a = game_a.outcome_class()
    oc_b = game_b.outcome_class()
    oc_s = game_s.outcome_class()

    col1, col2, col3, col4, col5 = st.columns([2, 1, 2, 1, 2])
    with col1:
        _outcome_card(game_a_name, oc_a, game_a.grundy_value())
    with col2:
        st.markdown(
            f'<div style="text-align:center;padding-top:1.5rem;'
            f'font-family:\'IBM Plex Mono\',monospace;font-size:1.5rem;color:{MUTED};">+</div>',
            unsafe_allow_html=True,
        )
    with col3:
        _outcome_card(game_b_name, oc_b, game_b.grundy_value())
    with col4:
        st.markdown(
            f'<div style="text-align:center;padding-top:1.5rem;'
            f'font-family:\'IBM Plex Mono\',monospace;font-size:1.5rem;color:{MUTED};">=</div>',
            unsafe_allow_html=True,
        )
    with col5:
        g_s = game_a.grundy_value() ^ game_b.grundy_value()
        _outcome_card(f"{game_a_name} + {game_b_name}", oc_s, g_s, highlight=True)

    # ── XOR explanation ─────────────────────────────────────────────────
    ga = game_a.grundy_value()
    gb = game_b.grundy_value()
    g_xor = ga ^ gb
    st.markdown(
        f'<div class="insight-card">'
        f'G({game_a_name}) ⊕ G({game_b_name}) = {ga} ⊕ {gb} = <b style="color:{CYAN}">{g_xor}</b>'
        f'{"  →  N-position (first player wins)" if g_xor != 0 else "  →  P-position (second player wins)"}'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Tree visualizations ─────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<p class="nav-label">Game Trees</p>', unsafe_allow_html=True)

    tab_a, tab_b, tab_sum = st.tabs([f"Game A: {game_a_name}", f"Game B: {game_b_name}", f"Sum: {game_a_name}+{game_b_name}"])

    with tab_a:
        _render_game_tree(game_a, f"Game A — {game_a_name}", max_depth=3)
    with tab_b:
        _render_game_tree(game_b, f"Game B — {game_b_name}", max_depth=3)
    with tab_sum:
        _render_game_tree(game_s, f"Sum — {game_a_name}+{game_b_name}", max_depth=2)

    # ── Theory cards ────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("📐 Outcome Classes — P, N, L, R", expanded=False):
        _render_outcome_theory()

    with st.expander("💡 Why G(A+B) = G(A) XOR G(B)?", expanded=False):
        _render_sum_theory()


def _outcome_card(name: str, outcome: str, grundy: int, highlight: bool = False):
    color = OUTCOME_COLORS.get(outcome, MUTED)
    border = f"border: 2px solid {AMBER};" if highlight else f"border: 1px solid {BORDER};"
    outcome_labels = {
        "P": "P-pos (2nd wins)",
        "N": "N-pos (1st wins)",
        "L": "Left wins",
        "R": "Right wins",
    }
    st.markdown(
        f'<div class="metric-box" style="{border}">'
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.75rem;color:{MUTED};margin-bottom:4px;">{name}</div>'
        f'<div class="metric-value" style="color:{color};">{outcome}</div>'
        f'<div class="metric-label">{outcome_labels.get(outcome, outcome)}</div>'
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.75rem;color:{MUTED};margin-top:4px;">G = {grundy}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_game_tree(game: GameNode, title: str, max_depth: int = 3):
    nodes, edges, _ = collect_nodes_edges(game, max_depth=max_depth)

    if len(nodes) > 80:
        st.info(f"Tree has {len(nodes)} nodes — showing depth {max_depth}. Increase depth limit to see more.")

    # Build positions using hierarchical layout via networkx
    G = nx.DiGraph()
    for n in nodes:
        G.add_node(n["id"], **n)
    for e in edges:
        G.add_edge(e["from"], e["to"], label=e["label"])

    # Assign positions by depth
    by_depth: dict[int, list] = {}
    for n in nodes:
        d = n["depth"]
        by_depth.setdefault(d, []).append(n["id"])

    pos = {}
    for depth, ids in by_depth.items():
        n_ids = len(ids)
        for j, nid in enumerate(ids):
            pos[nid] = ((j + 0.5) / n_ids, -depth)

    edge_x, edge_y = [], []
    edge_label_x, edge_label_y, edge_labels = [], [], []
    for e in edges:
        if e["from"] in pos and e["to"] in pos:
            x0, y0 = pos[e["from"]]
            x1, y1 = pos[e["to"]]
            edge_x += [x0, x1, None]
            edge_y += [y0, y1, None]
            edge_label_x.append((x0 + x1) / 2)
            edge_label_y.append((y0 + y1) / 2)
            edge_labels.append(e["label"])

    fig = go.Figure()

    # Edges
    fig.add_trace(go.Scatter(
        x=edge_x, y=edge_y,
        mode="lines",
        line=dict(color=BORDER, width=1.5),
        hoverinfo="skip",
        showlegend=False,
    ))

    # Edge labels
    if edge_label_x:
        fig.add_trace(go.Scatter(
            x=edge_label_x, y=edge_label_y,
            mode="text",
            text=edge_labels,
            textfont=dict(family="IBM Plex Mono", size=10, color=MUTED),
            hoverinfo="skip",
            showlegend=False,
        ))

    # Nodes
    for n in nodes:
        if n["id"] not in pos:
            continue
        x, y = pos[n["id"]]
        color = OUTCOME_COLORS.get(n["outcome"], MUTED)
        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="markers+text",
            marker=dict(size=28, color=color, line=dict(width=2, color=SURFACE)),
            text=[n["label"] or n["outcome"]],
            textfont=dict(family="IBM Plex Mono", size=9, color=SURFACE),
            textposition="middle center",
            hovertemplate=f"Outcome: {n['outcome']}<br>Label: {n['label']}<extra></extra>",
            showlegend=False,
        ))

    fig.update_layout(
        title=dict(text=title, font=dict(family="IBM Plex Mono", size=12, color=TEXT)),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=280,
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.05, 1.05]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        showlegend=False,
    )

    # Legend
    for oc, color in OUTCOME_COLORS.items():
        labels = {"P": "P (2nd wins)", "N": "N (1st wins)", "L": "L (Left wins)", "R": "R (Right wins)"}
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(size=10, color=color),
            name=labels[oc],
            showlegend=True,
        ))

    fig.update_layout(
        legend=dict(
            font=dict(family="IBM Plex Mono", size=9, color=MUTED),
            bgcolor=SURFACE2,
            bordercolor=BORDER,
            orientation="h",
            y=-0.05,
        )
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_outcome_theory():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Four Outcome Classes</b> (under both normal and misère play):<br><br>"
        f'<span style="color:{CYAN}"><b>P</b></span> — Previous player wins (second player wins). '
        f'Both Left and Right lose if they move first.<br>'
        f'<span style="color:{AMBER}"><b>N</b></span> — Next player wins (first player wins). '
        f'Whoever moves first wins.<br>'
        f'<span style="color:{BLUE_E}"><b>L</b></span> — Left wins regardless of who moves first.<br>'
        f'<span style="color:{RED_E}"><b>R</b></span> — Right wins regardless of who moves first.'
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="insight-card">'
        "Impartial games (Left = Right moves) can only be P or N. "
        "Partizan games (different moves for each player) can be any of the four classes. "
        "The Sprague-Grundy theorem applies only to impartial games."
        "</div>",
        unsafe_allow_html=True,
    )


def _render_sum_theory():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Game Sum Theorem:</b> For impartial games A and B under normal play,<br>"
        "G(A + B) = G(A) ⊕ G(B)<br><br>"
        "In A+B, each player can move in either component on their turn. "
        "The Grundy value of the combined game is the XOR of the individual Grundy values."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Core intuition:</b> The losing player in a game sum will always be forced "
        "to make the last move. By maintaining XOR = 0 after every response, "
        "the winning player ensures the opponent always faces a losing position."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Notable identities:**\n"
        "- `* + * = 0` (two star games cancel)\n"
        "- `*n + *n = 0` for any n\n"
        "- `↑ + * = ↑*` (up-star)\n"
        "- Any game G satisfies `G + (-G) = 0`"
    )
