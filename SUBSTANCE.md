# Substance

## What an expert learns

At the paper's MNIST setting (100 clients, 10% participation, Dirichlet 0.3, alpha 0.01, 50 local epochs), FedDyn's speedup comes from the linear drift term and not from the proximal term or the extra local epochs: without it, rounds to 97.2% rose by 45 to 60 on 5 of 5 seeds, leaving the ablation slower than FedAvg.

## Strongest objection

The ablation keeps FedDyn's alpha and 50 local epochs, which were tuned for FedDyn, so it shows the linear term is needed at those settings, not that a tuned proximal method (FedProx at its own alpha and epochs) would lose. The supporting verdict also rests on Amendment 1: counting the timed-out seed 2 run as censored gives "inconclusive" (p = 0.1875).

## Auditor verdict

Accept. All 11 claims in claims.json resolve to their evidence, and the numbers match the validated results (96 of 96 validator checks, 5 of 5 planted corruptions rejected). The objection above is stated on the site, in FINDINGS.md and in the email, so the supporting verdict is not overstated. Limits that remain: one dataset, settings tuned for FedDyn, the verdict depends on Amendment 1, and 13 of 15 clean-rerun pairs were not rerun.
