# Unslop review

Checklist: Unslop by Damir Sokolovsky, skills/unslop/SKILL.md and references/signs.md at commit 620163e, CC BY 4.0. Reviewed on 2 December 2026 from three QA screenshots: desktop-home.png (QA run 1), tablet-text-200.png (QA run 2) and phone-text-250.png (QA run 3, the final run). The two tall enlarged-text images were tiled into contact sheets so the text could be read at its real size.

## Direction

- Product: a study page that checks whether the Step 2 stubbornness of Robust Opinion Maximization delivers, on Epinions, the worst-case public opinion that the Step 1 target promises.
- Character: exact, unhurried, plain.
- World: a surveyor's level book, with the promised level, the reading and the tolerance on one line.
- Moments: the gap ruler, and the saved case card on the first screen.
- Signature: the bench mark glyph at every promised level and on the margin line.

## Signs found and fixed

- Type, figures: Athelas draws only old-style figures, so "Step 1" read as "Step I" in the heading and the prose. Digits now come from Charter through a unicode-range face, and the phone screenshot at 250% shows lining figures.
- Type, mixed number formats: the "minus the Step 1 target" column mixed exponent and fixed decimals. It now uses one signed exponent format.
- Components, repeated badges: every claim ended in a bordered label box. The evidence label is now plain muted mono text with no border.
- Spacing, two values on one row: eta and the smallest stubbornness shared a row with a semicolon. They are now two rows.
- Layout at enlarged text: the ruler and the tables had minimum widths in rem, so at 200% text the ruler grew to twice its width and the margin line sat out of view. The ruler now has a 640 px minimum and the tables take the full width.
- Layout, page length: at 250% text on a phone the page was 41,754 px tall, and at 200% on a tablet 17,067 px. Chromium's full-page capture repeats the top of the page below 16,384 px (a pixel comparison of the image tail with its top gave a mean difference of 0.0), so both images ended with a second copy of the masthead. The method steps, the gap size per draw and its source, the graph check and the per-cell solver evidence moved into closed disclosures. The tablet page at 200% is now 13,897 px and captures cleanly. The phone page at 250% is still 26,235 px, so the part of that image below 16,384 px repeats the top.
- Copy: chained clauses joined by semicolons, the filler word "actually", the figurative verb "carries" and a "not X" contrast in the methods text were rewritten as plain statements during the humanizer pass.
- Copy, status line: the visually hidden status line measured 1 px wide and QA read it as squeezed text. It is now a visible, muted line.

## Checked and not present

Hue gradients, gradient text, glows, glass cards, emoji, uppercase tracked labels, headings above weight 500, italics for emphasis, exclamation marks, hype words, pill badges, equal card grids, entrance animations, hover scaling on cards and parallax. The only motion is the user-started step through the 8 budgets, which is hidden under reduced motion.

## Left as is

- At 250% text on a phone, the reproduction table and the comparison table scroll sideways inside their named regions, so their last column is out of view until the reader scrolls.
- The phone screenshot at 250% is taller than the capture limit, as described above. QA's overflow and narrow-text checks run on the live page, not on the image, and both passed at that size.
- On a wide desktop the paper and reproduction sections leave a broad right margin, because prose lines are capped at about 68 characters.
- The dark-scheme screenshot was not opened (3 screenshots at most). The axe check on the dark scheme passed in QA run 3.
