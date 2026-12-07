# Unslop review

Checklist: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens reviewed as images: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png (one crop of its middle section). The tablet 200% screenshot was not opened, to stay within 3 screenshot views; its overflow and narrow-column checks passed in qa/qa-report.json.

## Signs found and fixed

- Numbers in mixed formats: the first-screen paragraphs set round counts in Menlo inside Gill Sans sentences, so "48, 60, 45, 54" read as a code fragment next to proportional "55". Fixed: inline figures use the body face with tabular figures; Menlo stays only in the inspector's value column, file paths and chart labels.
- Broken words at large text: automatic hyphenation split "prox-50" and "lin-ear" at 250% text. Fixed: hyphens set to manual for paragraphs, list items and definition lists.
- Chart wasted its top fifth: the y range ran to 100% although every trace stops at 97.2%. Fixed: the range now ends at 98%, so the approach to the target uses the plot height.
- Chart squeezed at large text: the chart's minimum width was 30rem, which grew to 1,200 px at 250% text and pushed the cut marks out of view. Fixed: the minimum is 480 px, inside a focusable scroll region.

## Signs checked and absent

- Surfaces and colour: one neutral ramp, no gradients, glows or blobs. The accent appears on FedDyn's trace, its cut mark, the selected seed and the rule over the ablation column, and nowhere else.
- Type: headings in Charter at weight 400, sentence case, no tracked uppercase labels, no italics for emphasis.
- Icons: none; the legend uses line swatches.
- Copy: no exclamation marks, no hype words, no trailing periods on buttons or labels, every round count from claims.json.
- Components: one chart with three series, two of them neutral; no badges or pills.
- Motion: one user-started replay, pausable, off under reduced motion.

## Result

QA after the fixes: 39 of 39 checks pass (qa/qa-report.json). Earlier reports are in qa/history/.
