# UI spec: delivery check for Robust Opinion Maximization

## Audience and job

Readers are researchers in opinion dynamics and social network analysis, the paper's authors among them, and reviewers who open the page once. In under a minute they need to see the question, the answer with its denominator, the control in the same setting, and one saved case. After that they should be able to open any of the 48 saved cells, compare the promised value with the delivered one and with the paper's baselines, and download a record that a bundled checker accepts.

## Direction

- Product: a study page that asks whether the stubbornness values built by Step 2 of the paper deliver, on the Epinions graph, the worst-case public opinion that the Step 1 target promises.
- Character: exact, unhurried, plain.
- World: a surveyor's level book, where a promised level, a measured reading and a tolerance sit on one line. Warm paper, graphite ink, and field-book green (the cloth cover and the ink of a reduced level) for the one mark that matters.
- Moments: the gap ruler, which puts all 48 differences on one log scale against the 0.005 margin, and the saved case card on the first screen.
- Signature: the bench mark, a cut horizontal bar over a broad arrow, as cut into stone at a surveyed level. It marks the promised (Step 1) level wherever that level is shown: the saved case, the case inspector and the margin line on the ruler. No other ornament.

## Type pairing

- Athelas for headings and running text (book face, calm at 400 and 500). Fallback: Iowan Old Style, Georgia, serif.
- Avenir Next for labels, controls and table heads. Fallback: Avenir, Helvetica Neue, sans-serif.
- Menlo for figures, with tabular numbers. Fallback: SF Mono, ui-monospace, monospace.
- Weights 400 and 500 only. Sentence case everywhere. No italic for emphasis.
- Scale (rem): 0.8125, 0.875, 1, 1.125, 1.375, 1.75, 2.25. Body 1.0625rem at line height 1.55.

## Palette with contrast

Declared in palette.json and checked by `python3 -m prt contrast`. Light: page #f6f4ef, raised #fdfcf8, text #1d2125, secondary #474c53, muted #5a5f66, accent #007a5a (text and lines), accent fill #007a5a with #ffffff text. Dark: page #15171a, raised #1d2024, text #e9e6df, secondary #bdb9b0, muted #a5a199, accent #4cc49a with #15171a text on fills. Hairlines are the text color at 10% opacity. Semantic colors are not used: the result has no failing cell to flag.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 (16 below 40rem), 48 to 64 between sections, 8 to 12 inside a group.

## Layout archetype

Level book split. The first screen pairs the question and the finding (left, wider) with the saved case card and the one action (right). Below it, in order: the paper (what it set out to do and its method in plain terms), what I reproduced, what I added (with the gap ruler), the case inspector, then disclosures for the application, methods and limits, evidence, sources and licenses, and what is unrun. Every heading names its setting, so a claim about Figure 1 (a) never sits under a heading about another panel. Content width caps at 72rem; prose lines cap at about 68 characters.

## Signature visualisation

The gap ruler: six lanes, one per draw (seeds 42 to 47), on a log axis of promised minus delivered worst-case public opinion. Each lane carries one tick per noise budget. Gaps at or below zero (8 of 48) sit in a tray at the left edge, because a log axis cannot place them. A vertical accent line with the bench mark marks the 0.005 margin, and a dashed neutral line marks the worst cost of a 1% stubbornness error, for scale. The selected case in the inspector gets an accent ring. The chart sits in a named, focusable scroll region with a minimum width, so at 250% text it scrolls inside its frame and never squeezes its labels.

## Control states

Draw buttons and the budget select are 44px tall. Rest: raised surface, hairline border. Hover: one surface step. Pressed or selected: accent border and aria-pressed="true", text stays primary. Focus: 3px outline in the text color, offset 2px. Disabled is not used. The export button is the only filled accent control on the page. Errors: an explained message and a Retry button.

## Motion

One user-started playback steps the inspector through the 8 budgets for the selected draw, at 900 ms a step, then stops. It pauses on a hidden tab and on a second press. Under reduced motion the play button is hidden and the inspector stays static. No entrance animations, no hover scaling.

## Copy tone

Plain statements with denominators, first person singular where the study made a choice, the paper's own names for its curves (Robust, Nominal, Initial, Robust-N) and steps. Each claim shows its evidence label. Every number in prose comes from claims.json; the inspector's per-cell numbers come from data.json, which build/project_data.py writes from the validated seed files and build/check_projection.py compares back.

## References used

1. The paper's Figure 1 (a) and Algorithm and Theorem statements (arXiv 2610.41418v1). Decided the curve names, the gamma grid on the budget select and which values the reproduction table shows.
2. Unslop signs and passes by Damir Sokolovsky (CC BY 4.0, commit 620163e). Decided one accent used only for the promised level, the margin and the primary action; weights 400 and 500; sentence case labels; no glows, gradients or badges.
3. Ordnance Survey cut bench marks (a horizontal bar over a broad arrow at a surveyed height). Decided the signature glyph and the level book framing of promised, reading and tolerance.
4. Cleveland and McGill, Graphical Perception, JASA 1984. Decided position on a common scale (one log axis for all 48 gaps) instead of bars of different lengths per draw.
5. WCAG 2.2 contrast and target size. Decided the declared palette pairs and the 44px controls.
