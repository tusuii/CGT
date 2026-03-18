"""Theory Reference Page."""
import streamlit as st

CYAN     = "#00e5ff"
AMBER    = "#ffab00"
BLUE_E   = "#2979ff"
RED_E    = "#ff1744"
MUTED    = "#4a5568"


def render():
    st.markdown("## 📐 Theory Reference")
    st.markdown(
        '<p style="color:#4a5568;font-family:\'IBM Plex Mono\',monospace;font-size:0.85rem;">'
        "Key theorems, definitions, and results in Combinatorial Game Theory</p>",
        unsafe_allow_html=True,
    )

    sections = [
        ("Outcome Classes", _outcome_classes),
        ("Sprague-Grundy Theorem", _sprague_grundy),
        ("Nim Strategy + XOR as Nim-Addition", _nim_xor),
        ("Wythoff's Theorem + Golden Ratio", _wythoff_theorem),
        ("Surreal Number Construction", _surreal_construction),
        ("Hackenbush Correspondence", _hackenbush_correspondence),
        ("Nim-value Table for Common Games", _nimvalue_table),
        ("Further Reading", _further_reading),
    ]

    for title, fn in sections:
        with st.expander(title, expanded=False):
            fn()


def _outcome_classes():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Definition.</b> Under the normal play convention (last player to move wins), "
        "every combinatorial game belongs to exactly one of four outcome classes:<br><br>"
        f'<b style="color:{CYAN}">𝒫</b> &nbsp;—&nbsp; Previous player wins. Both players lose if they move first. '
        f'Second player wins with optimal play.<br>'
        f'<b style="color:{AMBER}">𝒩</b> &nbsp;—&nbsp; Next player wins. First player wins with optimal play.<br>'
        f'<b style="color:{BLUE_E}">ℒ</b> &nbsp;—&nbsp; Left wins regardless of who moves first.<br>'
        f'<b style="color:{RED_E}">ℛ</b> &nbsp;—&nbsp; Right wins regardless of who moves first.'
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Impartial games** (Left = Right moves) can only be 𝒫 or 𝒩. "
        "**Partizan games** (different options for each player) can be any of the four.\n\n"
        "Under the **misère convention** (last player to move *loses*), "
        "the outcome classes are the same but the P/N assignment changes — "
        "with Nim being the canonical example of where they differ."
    )

    st.markdown("**Examples:**")
    data = [
        ("{ | }", "0", "𝒫", "Empty game — second player wins (no moves)"),
        ("{0 | 0}", "*", "𝒩", "Star — first player wins (both can mirror)"),
        ("{0 | }", "1", "ℒ", "Left always wins — right has no moves"),
        ("{ | 0}", "-1", "ℛ", "Right always wins — left has no moves"),
        ("{0 | *}", "↑", "ℒ", "Up — Left wins regardless"),
    ]
    for notation, name, outcome, desc in data:
        color = {
            "𝒫": CYAN, "𝒩": AMBER, "ℒ": BLUE_E, "ℛ": RED_E
        }.get(outcome, MUTED)
        st.markdown(
            f'`{notation}` = **{name}** → '
            f'<span style="color:{color};font-weight:700;">{outcome}</span> — {desc}',
            unsafe_allow_html=True,
        )


def _sprague_grundy():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Sprague-Grundy Theorem.</b> Every finite impartial game under normal play "
        "is equivalent to a Nim heap. Specifically, each position P has a "
        "<em>Grundy value</em> (or nim-value) G(P) ∈ ℕ₀ such that P is equivalent to the "
        "Nim heap ∗G(P)."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Minimum Excludant (mex):** For a set S ⊆ ℕ₀, mex(S) is the smallest "
        "non-negative integer not in S.\n\n"
        "**Computation:**\n"
        "- Terminal positions (no moves): G = 0\n"
        "- Otherwise: G(P) = mex{ G(Q) : Q reachable from P in one move }\n\n"
        "**Consequence:** G(P) = 0 ⟺ P is a P-position."
    )
    st.markdown(
        '<div class="insight-card">'
        "The theorem was proved independently by Roland Sprague (1935) and Patrick Michael Grundy (1939). "
        "It reduces the complexity of analyzing arbitrary impartial games to a single number per position."
        "</div>",
        unsafe_allow_html=True,
    )


def _nim_xor():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Nim Strategy Theorem.</b> A Nim position (h₁, h₂, …, hₙ) is a P-position "
        "if and only if h₁ ⊕ h₂ ⊕ … ⊕ hₙ = 0, where ⊕ denotes bitwise XOR."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Why XOR = nim-addition:**\n\n"
        "Define ⊕ as the operation making equal values sum to 0: n ⊕ n = 0 for all n. "
        "This is forced by the mirror strategy: two equal heaps form a P-position. "
        "The only binary operation on ℕ₀ satisfying:\n"
        "1. n ⊕ n = 0\n"
        "2. Commutativity and associativity\n"
        "3. Cancellation\n"
        "…is bitwise XOR.\n\n"
        "**Proof sketch:**\n"
        "- XOR = 0 → P-position: every move creates XOR ≠ 0 (opponent always in N-pos)\n"
        "- XOR ≠ 0 → N-position: always possible to reduce one heap to achieve XOR = 0\n\n"
        "**Game sum:** G(A + B) = G(A) ⊕ G(B) for impartial games under normal play."
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Misère Nim:</b> The strategy is identical to normal Nim EXCEPT at the endgame. "
        "When all heaps have size ≤ 1, the P-position parity flips: "
        "you want an ODD number of remaining 1-heaps."
        "</div>",
        unsafe_allow_html=True,
    )


def _wythoff_theorem():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Wythoff's Theorem (1907).</b> The P-positions of Wythoff's game are exactly "
        "the pairs (⌊kφ⌋, ⌊kφ²⌋) for k = 0, 1, 2, …, "
        "where φ = (1+√5)/2 is the golden ratio and φ² = φ+1."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Beatty's Theorem:** If r, s > 1 are irrational with 1/r + 1/s = 1, "
        "then {⌊nr⌋ : n ∈ ℕ} and {⌊ns⌋ : n ∈ ℕ} partition ℕ.\n\n"
        "**Application to Wythoff:** Since 1/φ + 1/φ² = 1 (from φ² = φ+1), "
        "the sequences ⌊kφ⌋ and ⌊kφ²⌋ partition ℕ. "
        "This is precisely what's needed for Wythoff P-positions: "
        "every natural number appears in exactly one P-position pile.\n\n"
        "**Key values:** φ = 1.6180339…, φ² = 2.6180339…\n\n"
        "| k | ⌊kφ⌋ | ⌊kφ²⌋ |\n"
        "|---|-------|--------|\n"
        "| 1 | 1     | 2      |\n"
        "| 2 | 3     | 5      |\n"
        "| 3 | 4     | 7      |\n"
        "| 4 | 6     | 10     |\n"
        "| 5 | 8     | 13     |"
    )


def _surreal_construction():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Conway's Construction (1976).</b> A surreal number is a pair {L | R} "
        "where L and R are sets of surreal numbers with no element of L greater than "
        "any element of R. The value is the simplest number strictly between sup(L) and inf(R)."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Construction by day:**\n\n"
        "- Day 0: {|} = 0\n"
        "- Day 1: {0|} = 1,  {|0} = −1\n"
        "- Day 2: {1|} = 2,  {|−1} = −2,  {0|1} = 1/2,  {−1|0} = −1/2\n"
        "- Day 3: 3, −3, 3/2, −3/2, 1/4, −1/4, 3/4, −3/4\n"
        "- Day ω: all integers and dyadic rationals\n\n"
        "**Arithmetic:** Surreal numbers form an ordered field containing ℝ and the ordinals. "
        "All dyadic rationals (fractions with power-of-2 denominators) appear at finite birthday."
    )
    st.markdown(
        '<div class="insight-card">'
        "The surreal numbers were invented by Conway while analyzing Go endgames. "
        "He discovered that combinatorial game positions naturally have values that "
        "extend beyond ordinary numbers — and that all real numbers and ordinals "
        "embed as special cases."
        "</div>",
        unsafe_allow_html=True,
    )


def _hackenbush_correspondence():
    st.markdown(
        '<div class="theorem-card">'
        "<b>Hackenbush String Theorem.</b> The surreal value of a Hackenbush string "
        "equals the surreal number whose sign expansion is the sequence of edge colors "
        "read from ground upward (Blue/Left = +, Red/Right = −)."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "**Sign expansion algorithm:**\n"
        "Start at 0 in the surreal tree. "
        "For each edge from ground upward:\n"
        "- Blue (+): current position becomes the new lower bound; step right\n"
        "- Red (−): current position becomes the new upper bound; step left\n"
        "The surreal number you reach is the game value.\n\n"
        "**Examples:**\n"
        "| String | Signs | Value |\n"
        "|--------|-------|-------|\n"
        "| B      | +     | 1     |\n"
        "| R      | −     | −1    |\n"
        "| BR     | +−    | 1/2   |\n"
        "| BRR    | +−−   | 1/4   |\n"
        "| BBR    | ++−   | 3/2   |\n"
        "| BRB    | +−+   | 3/4   |\n"
        "| BRRB   | +−−+  | 3/8   |"
    )
    st.markdown(
        '<div class="insight-card">'
        "<b>Connection to binary:</b> The sign expansion of a dyadic rational p/2ⁿ "
        "is directly related to its binary representation. "
        "Positive integers = all +, halving = append −, "
        "then adding fractions = mixing colors. "
        "Hackenbush literally draws binary fractions."
        "</div>",
        unsafe_allow_html=True,
    )


def _nimvalue_table():
    st.markdown("**Grundy values for common games:**")
    st.markdown(
        "| Game | G(n) | Notes |\n"
        "|------|------|-------|\n"
        "| Nim heap n | n | G(n) = n by mex pattern |\n"
        "| Subtraction {1,2} | n mod 3 | Repeating period 3 |\n"
        "| Subtraction {1,2,3} | n mod 4 | Repeating period 4 |\n"
        "| Mock Turtles | see below | Complex pattern |\n"
        "| Turning Turtles (flip 1) | n | Same as Nim |\n"
        "| Ruschendorf (Ruler) | v₂(n)+1 | 2-adic valuation |\n"
        "| Wythoff (1 pile) | n | Reduces to Nim |\n"
    )
    st.markdown(
        "**Mock Turtles** (flip up to 3 consecutive coins, rightmost face-up):\n"
        "G(n) follows the pattern: 0,1,2,3,1,5,6,7,2,9,10,11,3,… "
        "(related to nim-product of position by Nim-3)"
    )
    st.markdown(
        '<div class="insight-card">'
        "Not every game has a simple Grundy pattern. "
        "Mock Turtles, Turning Turtles, and many others have complex or fractal-like Grundy tables. "
        "The power of Sprague-Grundy is that whatever the pattern, "
        "XOR always gives the correct analysis of multi-game sums."
        "</div>",
        unsafe_allow_html=True,
    )


def _further_reading():
    st.markdown("**Essential texts:**")
    references = [
        ("Berlekamp, Conway, Guy", "Winning Ways for your Mathematical Plays (4 vols)",
         "1982/2001–2004", "The comprehensive reference. Volume 1 covers impartial games, Volumes 2–4 cover partizan games."),
        ("Conway", "On Numbers and Games (ONAG)",
         "1976/2001", "The original source for surreal numbers and combinatorial game theory as a mathematical field."),
        ("Albert, Nowakowski, Wolfe", "Lessons in Play",
         "2007", "Accessible introduction with solved examples. Good starting point."),
        ("Siegel", "Combinatorial Game Theory",
         "2013", "Modern graduate-level treatment with full proofs. Covers temperature theory and misère games."),
        ("Ferguson", "Game Theory (lecture notes)",
         "2014", "Free online; covers the core theory with clear exposition."),
    ]
    for authors, title, year, desc in references:
        st.markdown(
            f'<div class="theorem-card" style="margin-bottom:0.5rem;">'
            f'<b>{authors}</b> ({year})<br>'
            f'<em>{title}</em><br>'
            f'<small style="color:#4a5568;">{desc}</small>'
            f'</div>',
            unsafe_allow_html=True,
        )
