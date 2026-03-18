"""Lab 4 — Hackenbush Strings + Surreal Numbers."""
import streamlit as st
import plotly.graph_objects as go
from fractions import Fraction
from core.hackenbush import HackenbushString, hackenbush_sum, outcome_from_value
from core.surreal import SurrealNumber

CYAN     = "#00e5ff"
AMBER    = "#ffab00"
BLUE_E   = "#2979ff"
RED_E    = "#ff1744"
GREEN    = "#00e676"
SURFACE  = "#0f1419"
SURFACE2 = "#161e27"
BORDER   = "#1e2d3d"
MUTED    = "#4a5568"
TEXT     = "#cdd9e5"


def render():
    st.markdown("## 🔴🔵 Hackenbush Strings + Surreal Numbers")
    st.markdown(
        '<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
        "Draw colored edges · watch surreal numbers emerge from the sign expansion</p>",
        unsafe_allow_html=True,
    )

    # ── Session state ─────────────────────────────────────────────────
    if "hack_string" not in st.session_state:
        st.session_state.hack_string = "BRRB"
    if "hack_string_b" not in st.session_state:
        st.session_state.hack_string_b = "BR"
    if "surreal_depth" not in st.session_state:
        st.session_state.surreal_depth = 3

    tab_editor, tab_adder, tab_explorer = st.tabs([
        "String Editor", "Game Adder", "Surreal Explorer"
    ])

    with tab_editor:
        _render_editor()
    with tab_adder:
        _render_adder()
    with tab_explorer:
        _render_explorer()

    # ── Why it works ─────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("💡 Why does Hackenbush invent surreal numbers?", expanded=False):
        _render_why_surreal()


def _render_editor():
    st.markdown('<p class="nav-label">Hackenbush String Editor</p>', unsafe_allow_html=True)

    edges_str = st.session_state.hack_string
    hs = HackenbushString(edges_str)

    # ── Edge controls ─────────────────────────────────────────────────
    col_add, col_clear = st.columns([3, 1])
    with col_add:
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("＋ Blue (Left)", use_container_width=True):
                if len(hs) < 10:
                    st.session_state.hack_string = hs.add_edge('B').edges
                    st.rerun()
        with c2:
            if st.button("＋ Red (Right)", use_container_width=True):
                if len(hs) < 10:
                    st.session_state.hack_string = hs.add_edge('R').edges
                    st.rerun()
        with c3:
            if st.button("Remove Top", use_container_width=True):
                if len(hs) > 0:
                    st.session_state.hack_string = hs.edges[:-1]
                    st.rerun()
    with col_clear:
        if st.button("Clear", use_container_width=True):
            st.session_state.hack_string = ""
            st.rerun()

    # Quick presets
    st.markdown('<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.75rem;margin-top:4px;">Presets:</p>', unsafe_allow_html=True)
    pcols = st.columns(8)
    presets = ["B", "R", "BR", "BRR", "BBR", "BRB", "BRRB", "BBB"]
    for i, preset in enumerate(presets):
        with pcols[i]:
            if st.button(preset, key=f"preset_{preset}", use_container_width=True):
                st.session_state.hack_string = preset
                st.rerun()

    # ── Canvas visualization ──────────────────────────────────────────
    edges_str = st.session_state.hack_string
    hs = HackenbushString(edges_str)
    _render_hackenbush_canvas(hs, "string_a")

    # ── Computation panel ─────────────────────────────────────────────
    st.markdown("---")
    _render_computation_panel(hs)

    # ── Toggle edges ─────────────────────────────────────────────────
    if len(hs) > 0:
        st.markdown('<p class="nav-label">Toggle Edge Color</p>', unsafe_allow_html=True)
        edge_cols = st.columns(min(len(hs), 10))
        for i in range(len(hs)):
            with edge_cols[i]:
                ch = hs.edges[i]
                color_label = "🔵" if ch == 'B' else "🔴"
                if st.button(f"E{i+1}\n{color_label}", key=f"toggle_{i}"):
                    new_hs = hs.toggle_edge(i)
                    st.session_state.hack_string = new_hs.edges
                    st.rerun()


def _render_adder():
    st.markdown('<p class="nav-label">String A + String B</p>', unsafe_allow_html=True)

    col_a, col_plus, col_b = st.columns([5, 1, 5])

    with col_a:
        st.markdown("**String A**")
        hs_a = HackenbushString(st.session_state.hack_string)
        _render_hackenbush_canvas(hs_a, "adder_a", height=200)
        val_a = hs_a.surreal_value()
        st.markdown(
            f'<div class="metric-box">'
            f'<div class="metric-label">String A: {hs_a.edges or "(empty)"}</div>'
            f'<div class="metric-value" style="color:{CYAN};">{val_a}</div>'
            f'<div class="metric-label">sign: {hs_a.sign_expansion() or "∅"}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col_plus:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown(
            f'<div style="text-align:center;font-family:\'IBM Plex Mono\',monospace;font-size:2rem;color:{MUTED};">+</div>',
            unsafe_allow_html=True,
        )

    with col_b:
        st.markdown("**String B**")
        new_b = st.text_input(
            "Edit String B (B=blue, R=red)",
            value=st.session_state.hack_string_b,
            max_chars=10,
            label_visibility="collapsed",
            key="hack_b_input",
        ).upper()
        new_b = ''.join(c for c in new_b if c in 'BR')
        st.session_state.hack_string_b = new_b
        hs_b = HackenbushString(new_b)
        _render_hackenbush_canvas(hs_b, "adder_b", height=200)
        val_b = hs_b.surreal_value()
        st.markdown(
            f'<div class="metric-box">'
            f'<div class="metric-label">String B: {hs_b.edges or "(empty)"}</div>'
            f'<div class="metric-value" style="color:{AMBER};">{val_b}</div>'
            f'<div class="metric-label">sign: {hs_b.sign_expansion() or "∅"}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # Sum
    st.markdown("---")
    total = hackenbush_sum(hs_a, hs_b)
    outcome = outcome_from_value(total)
    color = CYAN if total.value > 0 else (RED_E if total.value < 0 else AMBER)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">A value</div>'
            f'<div class="metric-value" style="color:{CYAN};">{val_a}</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-box"><div class="metric-label">B value</div>'
            f'<div class="metric-value" style="color:{AMBER};">{val_b}</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="metric-box" style="border: 2px solid {AMBER};">'
            f'<div class="metric-label">A + B</div>'
            f'<div class="metric-value" style="color:{color};">{total}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="theorem-card" style="border-left-color:{color};">'
        f'<b>{outcome}</b>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_explorer():
    st.markdown('<p class="nav-label">Surreal Number Tree</p>', unsafe_allow_html=True)

    depth = st.slider("Tree depth", 1, 5, st.session_state.surreal_depth, key="surreal_depth_slider")
    st.session_state.surreal_depth = depth

    # Current string value
    hs = HackenbushString(st.session_state.hack_string)
    current_val = hs.surreal_value().value

    _render_surreal_tree(depth, highlight_val=current_val)

    # Sign expansion explorer
    st.markdown("---")
    st.markdown('<p class="nav-label">Sign Expansion ↔ Surreal Number</p>', unsafe_allow_html=True)

    col_sig, col_frac = st.columns(2)
    with col_sig:
        st.markdown("**From sign expansion:**")
        sig_input = st.text_input(
            "Signs (+/-)",
            value="+-+",
            max_chars=8,
            key="sig_input",
        ).strip()
        sig_input = ''.join(c for c in sig_input if c in '+-')
        if sig_input:
            s = SurrealNumber.from_sign_expansion(sig_input)
            st.markdown(
                f'<div class="metric-box">'
                f'<div class="metric-label">Sign: {sig_input}</div>'
                f'<div class="metric-value" style="color:{CYAN};">{s}</div>'
                f'<div class="metric-label">Born day {s.birthday()}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    with col_frac:
        st.markdown("**From dyadic fraction:**")
        col_n, col_d = st.columns(2)
        with col_n:
            num = st.number_input("Numerator", value=3, min_value=-32, max_value=32, key="frac_num")
        with col_d:
            denom_exp = st.selectbox("Denominator", [1, 2, 4, 8, 16], index=2, key="frac_denom")
        if denom_exp:
            try:
                s = SurrealNumber.from_dyadic(int(num), int(denom_exp))
                exp = s.sign_expansion()
                st.markdown(
                    f'<div class="metric-box">'
                    f'<div class="metric-label">{num}/{denom_exp}</div>'
                    f'<div class="metric-value" style="color:{AMBER};">{s}</div>'
                    f'<div class="metric-label">Sign: {exp or "∅"} | Day {s.birthday()}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            except Exception:
                st.error("Invalid fraction")


def _render_hackenbush_canvas(hs: HackenbushString, key: str, height: int = 280):
    """Render Hackenbush string as an SVG-style Plotly chart."""
    n = len(hs)
    fig = go.Figure()

    # Ground line
    fig.add_shape(
        type="line", x0=0, y0=0, x1=1, y1=0,
        line=dict(color=MUTED, width=3),
    )
    fig.add_annotation(
        x=0.5, y=-0.25,
        text="ground",
        showarrow=False,
        font=dict(family="IBM Plex Mono", size=9, color=MUTED),
    )

    # Edges as rectangles stacked vertically
    for i, ch in enumerate(hs.edges):
        color = BLUE_E if ch == 'B' else RED_E
        label = "B" if ch == 'B' else "R"
        y0 = i * 0.8 + 0.1
        y1 = (i + 1) * 0.8 - 0.1

        fig.add_shape(
            type="rect",
            x0=0.35, y0=y0 + 0.1,
            x1=0.65, y1=y1 - 0.1,
            fillcolor=color,
            line=dict(width=0),
            opacity=0.85,
        )
        fig.add_annotation(
            x=0.5, y=(y0 + y1) / 2,
            text=label,
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=12, color="#fff", weight=700),
        )
        # Edge number
        fig.add_annotation(
            x=0.7, y=(y0 + y1) / 2,
            text=str(i + 1),
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=9, color=MUTED),
        )

    if n == 0:
        fig.add_annotation(
            x=0.5, y=0.5,
            text="(empty string)",
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=11, color=MUTED),
        )

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE2,
        height=height,
        margin=dict(l=10, r=10, t=10, b=30),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, 1]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                   range=[-0.4, max(n * 0.8 + 0.4, 1.5)]),
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=key)


def _render_computation_panel(hs: HackenbushString):
    sv = hs.surreal_value()
    sign = hs.sign_expansion()
    lset = sv.left_set()
    rset = sv.right_set()
    l_str = ", ".join(str(s) for s in lset) if lset else ""
    r_str = ", ".join(str(s) for s in rset) if rset else ""

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f'<div class="metric-box">'
            f'<div class="metric-label">String</div>'
            f'<div class="metric-value" style="color:{CYAN};font-size:1.4rem;">{hs.edges or "∅"}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="metric-box">'
            f'<div class="metric-label">Sign Expansion</div>'
            f'<div class="metric-value" style="color:{AMBER};font-size:1.4rem;">{sign or "∅"}</div>'
            f'<div class="metric-label">B→+  R→−</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col3:
        color = CYAN if sv.value > 0 else (RED_E if sv.value < 0 else MUTED)
        st.markdown(
            f'<div class="metric-box">'
            f'<div class="metric-label">Surreal Value</div>'
            f'<div class="metric-value" style="color:{color};">{sv}</div>'
            f'<div class="metric-label">Born day {sv.birthday()}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # {L | R} notation
    st.markdown(
        f'<div class="theorem-card">'
        f'<b>Conway notation:</b> {{ {l_str} | {r_str} }}'
        f'<br><small style="color:{MUTED};">Tree path: {sv.surreal_tree_path() or "root (0)"}</small>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_surreal_tree(depth: int, highlight_val: Fraction | None = None):
    tree_nodes = SurrealNumber.surreal_tree(depth)

    # Group by depth (birthday)
    by_day: dict[int, list] = {}
    for n in tree_nodes:
        by_day.setdefault(n["birthday"], []).append(n)

    for d in by_day:
        by_day[d].sort(key=lambda x: x["value"])

    fig = go.Figure()

    pos = {}
    for d, nodes in by_day.items():
        n_nodes = len(nodes)
        for j, node in enumerate(nodes):
            pos[str(node["value"])] = ((j + 0.5) / n_nodes, -d)

    # Draw edges
    for node in tree_nodes:
        if node["parent"] is not None and node["parent"] in pos and str(node["value"]) in pos:
            x0, y0 = pos[node["parent"]]
            x1, y1 = pos[str(node["value"])]
            fig.add_trace(go.Scatter(
                x=[x0, x1], y=[y0, y1],
                mode="lines",
                line=dict(color=BORDER, width=1),
                hoverinfo="skip",
                showlegend=False,
            ))

    # Draw nodes
    for node in tree_nodes:
        key = str(node["value"])
        if key not in pos:
            continue
        x, y = pos[key]
        is_highlight = highlight_val is not None and node["value"] == highlight_val
        marker_color = AMBER if is_highlight else CYAN
        marker_size = 30 if is_highlight else 22
        text_color = SURFACE if not is_highlight else SURFACE
        border_color = "#fff" if is_highlight else SURFACE

        fig.add_trace(go.Scatter(
            x=[x], y=[y],
            mode="markers+text",
            marker=dict(
                size=marker_size,
                color=marker_color,
                line=dict(width=2 if is_highlight else 1, color=border_color),
            ),
            text=[node["display"]],
            textfont=dict(family="IBM Plex Mono", size=9, color=SURFACE),
            textposition="middle center",
            hovertemplate=(
                f"Value: {node['display']}<br>"
                f"Sign: {node['sign_expansion'] or '∅'}<br>"
                f"Born: day {node['birthday']}<extra></extra>"
            ),
            showlegend=False,
        ))

        # Day label on left
        if str(node["value"]) == "0":
            fig.add_annotation(
                x=-0.02, y=y,
                text=f"Day {node['birthday']}",
                showarrow=False,
                font=dict(family="IBM Plex Mono", size=8, color=MUTED),
                xanchor="right",
            )

    max_depth = max(by_day.keys()) if by_day else 0
    for d in range(max_depth + 1):
        fig.add_annotation(
            x=-0.02, y=-d,
            text=f"Day {d}",
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=8, color=MUTED),
            xanchor="right",
        )

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=180 + depth * 90,
        margin=dict(l=50, r=10, t=20, b=20),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.1, 1.05]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    )

    if highlight_val is not None:
        fig.add_annotation(
            x=0.02, y=0,
            text=f"★ = current string value ({SurrealNumber(highlight_val)})",
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=9, color=AMBER),
            xanchor="left",
        )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_why_surreal():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Hackenbush String Theorem:</b> The value of a Hackenbush string equals "
        "the surreal number whose sign expansion is the sequence of edge colors "
        "(Blue = +, Red = −), read from ground upward."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Core intuition:</b> Sign expansions ARE the binary tree search path. "
        "Starting from 0, each + says 'go right' and each − says 'go left' in the surreal number tree. "
        "By drawing Hackenbush strings you are literally tracing paths through a tree "
        "that John Conway defined on purely logical grounds. "
        "You invented surreal numbers — you just didn't know it."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Why every dyadic rational is a Hackenbush string:**\n\n"
        "Every dyadic rational p/2ⁿ has a finite binary expansion, "
        "which maps to a finite sign string, which is a Hackenbush string. "
        "Integers are all-Blue (n Bs = n) or all-Red (n Rs = −n) strings. "
        "Fractions require mixed colors: BR = 1/2, BRR = 1/4, BBR = 3/2."
    )
