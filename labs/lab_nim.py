"""Lab 1 — Nim Solver + Sprague-Grundy."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from core.sprague_grundy import (
    grundy_position, is_p_position, winning_move_nim,
    winning_move_misere, is_p_position_misere,
    compute_mex_table, xor_binary_display,
)

CYAN  = "#00e5ff"
AMBER = "#ffab00"
RED   = "#ff1744"
SURFACE  = "#0f1419"
SURFACE2 = "#161e27"
BORDER   = "#1e2d3d"
MUTED    = "#4a5568"
TEXT     = "#cdd9e5"


def render():
    st.markdown("## ⚡ Nim Solver + Sprague-Grundy")
    st.markdown(
        '<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
        "Build heaps · watch XOR · find the winning move</p>",
        unsafe_allow_html=True,
    )

    # ── Session state ──────────────────────────────────────────────────
    if "nim_heaps" not in st.session_state:
        st.session_state.nim_heaps = [3, 5, 7]
    if "nim_mode" not in st.session_state:
        st.session_state.nim_mode = "normal"
    if "nim_play_active" not in st.session_state:
        st.session_state.nim_play_active = False
    if "nim_computer_turn" not in st.session_state:
        st.session_state.nim_computer_turn = False
    if "nim_game_over" not in st.session_state:
        st.session_state.nim_game_over = False
    if "nim_winner" not in st.session_state:
        st.session_state.nim_winner = ""
    if "nim_last_move" not in st.session_state:
        st.session_state.nim_last_move = ""

    heaps = st.session_state.nim_heaps
    mode  = st.session_state.nim_mode

    # ── Controls row ───────────────────────────────────────────────────
    col_ctrl, col_mode = st.columns([3, 1])
    with col_ctrl:
        st.markdown('<p class="nav-label">Heaps</p>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("＋ Add Heap", use_container_width=True):
                if len(heaps) < 6:
                    heaps.append(3)
                    st.session_state.nim_heaps = heaps
        with c2:
            if st.button("－ Remove Heap", use_container_width=True):
                if len(heaps) > 1:
                    heaps.pop()
                    st.session_state.nim_heaps = heaps
        with c3:
            if st.button("Reset Heaps", use_container_width=True):
                st.session_state.nim_heaps = [3, 5, 7]
                heaps = st.session_state.nim_heaps
    with col_mode:
        st.markdown('<p class="nav-label">Convention</p>', unsafe_allow_html=True)
        new_mode = st.radio(
            "Convention",
            ["normal", "misère"],
            index=0 if mode == "normal" else 1,
            label_visibility="collapsed",
        )
        st.session_state.nim_mode = new_mode
        mode = new_mode

    # ── Heap sliders ───────────────────────────────────────────────────
    st.markdown("---")
    heap_cols = st.columns(len(heaps))
    for i, col in enumerate(heap_cols):
        with col:
            val = st.slider(
                f"Heap {i+1}",
                min_value=0, max_value=15,
                value=heaps[i],
                key=f"heap_slider_{i}",
            )
            heaps[i] = val
    st.session_state.nim_heaps = heaps

    # ── Heap visualizer ────────────────────────────────────────────────
    _render_heap_viz(heaps)

    # ── XOR analysis ───────────────────────────────────────────────────
    st.markdown("---")
    col_analysis, col_move = st.columns([1, 1])

    with col_analysis:
        _render_xor_display(heaps, mode)

    with col_move:
        _render_winning_move(heaps, mode)

    # ── MEX table ──────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("📊 MEX Table — Grundy value computation", expanded=False):
        _render_mex_table()

    # ── Why XOR? ───────────────────────────────────────────────────────
    with st.expander("💡 Why does XOR work?", expanded=False):
        _render_why_xor()

    # ── Play mode ──────────────────────────────────────────────────────
    st.markdown("---")
    _render_play_mode(heaps, mode)


def _render_heap_viz(heaps: list[int]):
    """Render stone heaps using Plotly."""
    fig = go.Figure()
    max_h = max(heaps) if heaps else 1

    for i, h in enumerate(heaps):
        for s in range(h):
            fig.add_trace(go.Scatter(
                x=[i],
                y=[s + 0.5],
                mode="markers",
                marker=dict(
                    size=22,
                    color=CYAN,
                    line=dict(width=2, color=SURFACE),
                    symbol="circle",
                ),
                hoverinfo="skip",
                showlegend=False,
            ))
        # Heap label
        fig.add_annotation(
            x=i, y=-0.7,
            text=f"Heap {i+1}<br><b>{h}</b>",
            showarrow=False,
            font=dict(family="IBM Plex Mono", size=11, color=MUTED),
        )

    fig.update_layout(
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=max(150, max_h * 30 + 80),
        margin=dict(l=10, r=10, t=10, b=50),
        xaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=[-0.6, len(heaps) - 0.4],
        ),
        yaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=[-1, max_h + 0.5],
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_xor_display(heaps: list[int], mode: str):
    st.markdown('<p class="nav-label">Grundy Analysis</p>', unsafe_allow_html=True)
    data = xor_binary_display(heaps)
    bits = data["bits"]
    xor_val = data["xor"]
    xor_bin = data["xor_bin"]

    # Build XOR table HTML
    col_labels = [f"Bit {bits-1-j}" for j in range(bits)]
    rows_html = ""
    for i, (h, hbin) in enumerate(zip(heaps, data["heap_bins"])):
        cells = "".join(
            f'<td class="{"xor-highlight" if b == "1" else ""}">{b}</td>'
            for b in hbin
        )
        rows_html += f"<tr><td><b>Heap {i+1} ({h})</b></td>{cells}<td><b>{h}</b></td></tr>"

    # XOR row
    xor_cells = "".join(
        f'<td style="color:{CYAN};font-weight:700;">{b}</td>'
        for b in xor_bin
    )
    rows_html += f'<tr class="xor-row"><td><b>XOR</b></td>{xor_cells}<td style="color:{CYAN};font-weight:700;">{xor_val}</td></tr>'

    header_cells = "".join(f"<th>{c}</th>" for c in col_labels)
    table_html = f"""
    <table class="xor-table">
      <thead><tr><th>Heap</th>{header_cells}<th>Dec</th></tr></thead>
      <tbody>{rows_html}</tbody>
    </table>
    """
    st.markdown(table_html, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if mode == "normal":
        p_pos = is_p_position(heaps)
    else:
        p_pos = is_p_position_misere(heaps)

    if p_pos:
        st.markdown(
            f'<div class="p-position">P-POSITION — XOR = 0 — YOU LOSE (optimal opponent)</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="n-position">N-POSITION — XOR ≠ 0 — YOU WIN</div>',
            unsafe_allow_html=True,
        )

    if mode == "misère":
        st.markdown(
            '<p style="color:#4a5568;font-size:0.75rem;font-family:\'IBM Plex Mono\',monospace;margin-top:6px;">'
            "misère convention: last player to move LOSES</p>",
            unsafe_allow_html=True,
        )


def _render_winning_move(heaps: list[int], mode: str):
    st.markdown('<p class="nav-label">Winning Move</p>', unsafe_allow_html=True)

    if mode == "normal":
        move = winning_move_nim(heaps)
    else:
        move = winning_move_misere(heaps)

    if move is None:
        st.markdown(
            '<div class="theorem-card" style="border-left-color:#ff1744;">'
            "No winning move exists.<br>"
            "<small>This is a P-position — with optimal play, the opponent wins.</small>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        heap_idx, remove = move
        new_heaps = list(heaps)
        new_heaps[heap_idx] -= remove
        new_xor = grundy_position(tuple(new_heaps))

        st.markdown(
            f'<div class="theorem-card">'
            f'Remove <b style="color:{AMBER}">{remove}</b> stone{"s" if remove > 1 else ""} '
            f'from <b style="color:{CYAN}">Heap {heap_idx+1}</b><br>'
            f'<small style="color:{MUTED};">'
            f'New state: {new_heaps} → XOR = {new_xor} = 0 ✓'
            f'</small>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Show new state visually
        st.markdown(
            f'<p style="font-family:\'IBM Plex Mono\',monospace;font-size:0.8rem;color:{MUTED};">'
            f'After move: ' +
            '  '.join(f'[{h}]' if j != heap_idx else f'<b style="color:{CYAN}">[{h}]</b>'
                      for j, h in enumerate(new_heaps)) +
            '</p>',
            unsafe_allow_html=True,
        )


def _render_mex_table():
    rows = compute_mex_table(12)
    data = {
        "n": [r["position"] for r in rows],
        "Reachable {0..n-1}": [str(r["reachable"]) if r["reachable"] else "∅" for r in rows],
        "mex = G(n)": [r["grundy"] for r in rows],
    }
    df = pd.DataFrame(data)
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "n": st.column_config.NumberColumn("n", width="small"),
            "mex = G(n)": st.column_config.NumberColumn("G(n) = mex", width="small"),
        },
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Pattern:</b> G(n) = n for every Nim heap — because from heap n you can reach "
        "every smaller heap, so mex{0,1,…,n−1} = n."
        "</div>",
        unsafe_allow_html=True,
    )


def _render_why_xor():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Sprague-Grundy Theorem:</b> Every impartial game under normal play is "
        "equivalent to a single Nim heap whose size equals the Grundy value."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Why XOR specifically?</b><br>"
        "XOR is the unique operation that makes two equal heaps sum to 0. "
        "Equal heaps = second player wins (mirror strategy). "
        "So <em>nim-addition</em> must satisfy n ⊕ n = 0 for all n. "
        "XOR is the only binary operation with this property on non-negative integers. "
        "From there, the full Sprague-Grundy theorem forces the rest."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Binary proof sketch:**\n\n"
        "Write heap sizes in binary. XOR each bit column independently. "
        "A P-position (loser) needs XOR = 0 across all bit columns. "
        "From any N-position you can always reduce one heap to make XOR = 0. "
        "From any P-position, every move creates a nonzero XOR — so the opponent restores it.",
    )


def _render_play_mode(heaps: list[int], mode: str):
    st.markdown("### 🎮 Play Mode — Human vs. Computer")

    if not st.session_state.nim_play_active:
        col_a, col_b = st.columns([1, 2])
        with col_a:
            if st.button("▶ Start Game", use_container_width=True):
                st.session_state.nim_play_active = True
                st.session_state.nim_computer_turn = False
                st.session_state.nim_game_over = False
                st.session_state.nim_winner = ""
                st.session_state.nim_last_move = ""
                st.rerun()
        with col_b:
            st.markdown(
                f'<p style="color:{MUTED};font-family:\'IBM Plex Mono\',monospace;font-size:0.8rem;">'
                f"Computer plays optimally. You move first. Convention: <b>{mode}</b></p>",
                unsafe_allow_html=True,
            )
        return

    play_heaps = heaps[:]

    if st.session_state.nim_game_over:
        st.markdown(
            f'<div class="theorem-card" style="border-left-color:{AMBER};">'
            f'<b>Game Over!</b> {st.session_state.nim_winner}'
            f'</div>',
            unsafe_allow_html=True,
        )
        if st.button("🔄 New Game"):
            st.session_state.nim_play_active = False
            st.session_state.nim_game_over = False
            st.rerun()
        return

    # Last move display
    if st.session_state.nim_last_move:
        st.markdown(
            f'<p style="color:{MUTED};font-family:\'IBM Plex Mono\',monospace;font-size:0.8rem;">'
            f"Last move: {st.session_state.nim_last_move}</p>",
            unsafe_allow_html=True,
        )

    # Check if game over
    if all(h == 0 for h in play_heaps):
        if mode == "normal":
            winner = "You took the last stone — Computer wins!" if st.session_state.nim_computer_turn else "You took the last stone — You win! 🎉"
        else:
            winner = "Computer took the last stone — You win! 🎉" if st.session_state.nim_computer_turn else "You took the last stone — Computer wins!"
        st.session_state.nim_winner = winner
        st.session_state.nim_game_over = True
        st.rerun()

    if st.session_state.nim_computer_turn:
        # Computer's move
        if mode == "normal":
            move = winning_move_nim(play_heaps)
        else:
            move = winning_move_misere(play_heaps)

        if move is None:
            # In losing position — take 1 from first non-empty heap
            for i, h in enumerate(play_heaps):
                if h > 0:
                    move = (i, 1)
                    break

        if move:
            hi, rm = move
            play_heaps[hi] -= rm
            st.session_state.nim_heaps = play_heaps
            st.session_state.nim_last_move = f"Computer removed {rm} from Heap {hi+1}"
            st.session_state.nim_computer_turn = False
            st.rerun()
    else:
        # Human's turn
        st.markdown(
            f'<p style="color:{CYAN};font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
            "Your turn — select a heap and number of stones to remove:</p>",
            unsafe_allow_html=True,
        )
        non_empty = [i for i, h in enumerate(play_heaps) if h > 0]
        if not non_empty:
            st.session_state.nim_game_over = True
            st.rerun()
            return

        col_h, col_r, col_btn = st.columns([1, 1, 1])
        with col_h:
            chosen_heap = st.selectbox(
                "Heap",
                options=non_empty,
                format_func=lambda i: f"Heap {i+1} (size {play_heaps[i]})",
                label_visibility="collapsed",
                key="play_heap_select",
            )
        with col_r:
            max_remove = play_heaps[chosen_heap] if chosen_heap is not None else 1
            remove_n = st.number_input(
                "Remove", min_value=1, max_value=max_remove, value=1,
                label_visibility="collapsed",
                key="play_remove_n",
            )
        with col_btn:
            if st.button("Make Move", use_container_width=True):
                play_heaps[chosen_heap] -= int(remove_n)
                st.session_state.nim_heaps = play_heaps
                st.session_state.nim_last_move = f"You removed {remove_n} from Heap {chosen_heap+1}"
                st.session_state.nim_computer_turn = True
                st.rerun()

    if st.button("⏹ End Game"):
        st.session_state.nim_play_active = False
        st.rerun()
