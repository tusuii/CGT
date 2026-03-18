# CGT Explorer — Combinatorial Game Theory Interactive Labs

## What This Is

A self-contained Streamlit application with four interactive "laboratories" for exploring Combinatorial Game Theory — Nim + Sprague-Grundy, Combinatorial Game Adder, Wythoff's Game, and Hackenbush Strings + Surreal Numbers. Designed for students and educators who want to build mathematical intuition by playing the actual games and watching the theory compute in real time. Deployed locally, run via `streamlit run app.py`.

## Core Value

The visitor plays the game and the math *emerges* — every lab must include a "Why does this work?" insight panel so users leave understanding the core intuition, not just having poked at a calculator.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Lab 1: Nim Solver + Sprague-Grundy — heap visualizer, live XOR display, MEX table, winning move highlighter, misère toggle, human vs. computer play mode
- [ ] Lab 2: Combinatorial Game Adder — game tree visualization, game sum computation, outcome class display, preset games, manual tree builder
- [ ] Lab 3: Wythoff's Game — interactive P/N position grid (up to 100×100), golden ratio convergence panel, Beatty partition visualizer, human vs. computer play mode
- [ ] Lab 4: Hackenbush Strings + Surreal Numbers — canvas edge editor, sign expansion → surreal value computation, surreal number tree visualization, two-string game adder
- [ ] Theory Reference page — eight sections covering outcome classes, Sprague-Grundy theorem, XOR proof, surreal construction, key theorems, further reading
- [ ] Dark terminal aesthetic — IBM Plex Mono + Libre Baskerville, #080c10 background, cyan (#00e5ff) P-positions, amber (#ffab00) N-positions
- [ ] Core math engines — memoized Grundy/mex, game tree + sum, Wythoff P-position calculator, surreal number arithmetic, Hackenbush sign expansion
- [ ] "Why does this work?" collapsible panel in every lab

### Out of Scope

- Thermography / temperature visualization — stretch goal, post-v1
- Tournament mode (play all 4 games in sequence) — stretch goal
- Additional game variants (Mock Turtles, Blue-Red Hackenbush trees, Domineering) — stretch
- Step-through proof explorer — too complex for v1
- PDF export with LaTeX — stretch goal
- Combinatorial game database (save/load custom games) — stretch goal
- Hosting / public deployment — local only for v1

## Context

- Based on a detailed design spec covering exact module structure, UI layout, color palette, typography, and build order
- Math content draws from Berlekamp/Conway/Guy "Winning Ways" and Conway "On Numbers and Games"
- Four outcome classes (P, N, L, R) and both normal play and misère conventions must be supported
- Hackenbush string → sign expansion → surreal value is the core mathematical chain for Lab 4
- Streamlit drawable canvas (`streamlit-drawable-canvas`) used for Hackenbush edge drawing
- Game tree visualization uses Plotly + NetworkX

## Constraints

- **Tech stack**: Python + Streamlit only — no JavaScript-heavy frontend
- **Dependencies**: As specified: streamlit≥1.35, plotly≥5.20, networkx≥3.2, numpy≥1.26, matplotlib≥3.8, sympy≥1.12, pandas≥2.1, streamlit-drawable-canvas≥0.9.3
- **Deployment**: Local only — `streamlit run app.py`, no cloud infra needed
- **Performance**: Grundy tables and Wythoff grids must be memoized — grid up to 100×100 must render without noticeable lag
- **Correctness**: All math must be verifiable against known results (Nim heap Grundy = n, Wythoff P-positions match φ sequence, Hackenbush BR = 1/2, BRR = 1/4, etc.)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Streamlit (not Dash/Gradio) | Fastest path to working interactive math app in pure Python | — Pending |
| `streamlit-drawable-canvas` for Hackenbush | Only viable SVG drawing primitive in Streamlit ecosystem | — Pending |
| Memoized pure-Python math engines (no sympy for Grundy) | sympy adds overhead; Grundy/mex is simple enough for stdlib + functools | — Pending |
| surreal.py uses `{L\|R}` linked structure (not numeric) | Needed to display Conway notation correctly; dyadic conversion is secondary | — Pending |
| Play modes for Nim + Wythoff only in v1 | These two games have clean optimal strategies; Game Adder and Hackenbush are harder to auto-play | — Pending |

---
*Last updated: 2026-03-18 after initialization*
