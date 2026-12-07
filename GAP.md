# Gap

## Demonstrated

FedDyn (Acar et al., ICLR 2021, arXiv 2111.04263v2) adds a per-device dynamic regularizer: device k minimizes its loss minus a linear term built from its accumulated past drift, plus (alpha/2) times the squared distance to the server model. The server keeps a running correction h. Table 2 reports rounds to a target test accuracy on MNIST, EMNIST-L, CIFAR-10 and CIFAR-100 under IID and Dirichlet label skew with 100 devices. On MNIST, 10% participation, Dirichlet 0.3, FedDyn reaches 97.2% in 37 rounds against 76 for FedAvg, 61 for FedProx and 68 model transmissions for SCAFFOLD. The convergence theory assumes exact local minimization; the experiments use SGD. Each table entry comes from one run; seeds and variance are not reported.

## Reproducible here

The MNIST rows: a 784-200-200-10 MLP, 100 clients with 600 points each, CPU only. One FedDyn round (about 11 clients x 50 epochs x 12 batches) takes about 8 seconds with our batched implementation; one FedAvg round takes about 2 seconds. The 97.2% target fits in under 10 minutes per method and seed. The 98.2% target (FedAvg 428 rounds) and the CIFAR rows do not fit the budget.

## Weakness

FedDyn differs from FedAvg in three ways at once in the MNIST experiments: 50 local epochs instead of 10, a proximal pull of strength alpha toward the server model, and the linear correction term from accumulated drift (plus the matching server-side h). The paper credits the speedup to the dynamic (linear) part, but Table 2 has no ablation that keeps the 50 epochs and the proximal term and removes only the linear term. FedProx in Table 2 uses mu 1e-4 and its own epoch count, so it does not isolate the linear term. A single unreported seed per cell also leaves the size of the FedDyn vs FedAvg gap uncertain.

## Prior work

The paper's own comparisons (FedProx, SCAFFOLD) test other drift corrections, not this ablation. Appendix section "alpha Sensitivity Analysis of FedDyn" (main.tex line 500 of the arXiv source) varies alpha for FedDyn on CIFAR-10, IID, 100 devices, 10% participation; it does not remove the linear term and does not use MNIST. A text search of the source for "ablation" found nothing. Later work was not searched (quick depth).

## Outcomes

- Useful: removing the linear term (same alpha, same 50 epochs) slows rounds to 97.2% by a clear margin across seeds, which supports the paper's mechanism; or it does not, which says the MNIST speedup comes from the epoch and proximal settings.
- Tie: the ablation's rounds to target fall within the equivalence margin of FedDyn's (PROTOCOL.md).
- Failure: the baseline ordering (FedDyn faster than FedAvg) does not reproduce on the development slice, or runs do not reach 97.2% within the round cap, so the comparison is unresolved.
