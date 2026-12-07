# UI spec

## Audience and job

A reader who knows federated learning, most likely the paper's authors or their students, with about two minutes. The page has one job: show what FedDyn claimed on MNIST, how close our reimplementation came, and what happened when we removed the linear drift term, with each number traceable to a saved file.

## Direction

- Product: an independent check of one FedDyn table row and one ablation of its regularizer.
- Character: exact, quiet, procedural.
- World: a server's round log. Each round the server hears from about 10 of 100 clients, averages, and writes one line. The page reads like that log: rounds counted, a target line, a stop.
- Moment: the single chart, three accuracy traces for one seed, each stopping at the round it first reaches 97.2%.
- Signature: cut marks. Each trace ends at a short vertical cut on the 97.2% line, labelled with its round. The same cut glyph marks the round counts in the text and the inspector.

## Type pairing

Charter for headings (serif, weight 400, sized for hierarchy), Gill Sans for body and controls, Menlo for round counts and file paths with tabular figures. All three ship with macOS; fallbacks are Georgia, system sans and ui-monospace.

## Palette and contrast

One neutral ramp, cool grey with a slight warm tilt. Accent #c46a86 (dusty rose) is used only for FedDyn's trace, its cut mark and the selected seed. Text in the accent hue uses the darker #8a3854. prox50 is near-black, FedAvg mid grey, so the ablation reads as "FedDyn without its colour". Every pair, light and dark, is in palette.json and checked with prt contrast (lowest text pair 5.21 to 1, lowest line pair 3.37 to 1).

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48. Sections are 48 apart, items inside a section 12 to 16. Reading measure capped at 68ch.

## Layout archetype

Server round log split. First screen: question and the paper's row on the left, our ablation result and its control on the right, then one action (inspect a seed). Below: the seed inspector (one application view with the one chart), then disclosures for the paper's method, our reproduction, the extension, limits, evidence and sources. Stacks to one column under 48rem and at large text.

## Signature visualisation

SVG line chart of test accuracy per round (active-client average) for the selected seed, y from 90% to 100% with only the 97.2% target labelled, x in rounds with only the three cut rounds labelled. Data comes from the validated progress files through public/data.json. The chart sits in a focusable scroll region with a text summary beside it.

## Control states

Seed buttons are a radio group: idle (hairline border), hover (surface step), focus (3px outline), selected (accent border and ink text, aria-checked). Replay: idle, playing, paused, done, shown as text in a status line. Export: idle, then a status line naming the file. Retry on data error.

## Motion

One user-started replay that draws the three traces round by round, at most 89 steps of 40 ms, pausable, stopped when the tab is hidden. Under reduced motion the replay button is hidden and the full chart is drawn at once. No other motion.

## Copy tone

Plain declarative sentences, numbers with denominators, sentence-case labels without trailing periods, no exclamation marks. Headings name their own setting (MNIST, 100 clients, 10% participation, Dirichlet 0.3).

## References and the decision each informed

1. The FedDyn paper's Table 2 (arXiv 2111.04263v2): the measure is rounds to a target accuracy, so the chart's x axis is rounds and the stop at the target is the signature.
2. Unslop signs list by Damir Sokolovsky (CC BY 4.0): one accent used on the one thing that matters, neutral chart series, no uppercase tracked labels.
3. The /ui skill design-thinking notes: avoid default cream-serif-terracotta and SaaS card kits, so the layout is a log split with hairlines, not cards.
4. WCAG 2.2 contrast and target size: 44px controls, 4.5 to 1 text, 3 to 1 lines.
