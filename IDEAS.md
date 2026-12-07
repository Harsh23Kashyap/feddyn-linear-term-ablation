# Ideas

## Candidates

1. Linear-term ablation: FedDyn with the linear drift term and server correction removed, keeping alpha 0.01 and 50 local epochs (a strong-proximal, long-local-training FedAvg). Tests whether the dynamic term drives the MNIST speedup.
2. Reported model choice: the authors' code reports accuracy of the plain average of active clients, while the method defines the server model as that average plus the h correction. Compare rounds to 97.2% for the two models on the same runs.
3. Seed variance of the headline gap: rerun FedDyn and FedAvg on several partition seeds and report the spread of rounds to 97.2%, which Table 2 does not give.
4. Alpha on MNIST under label skew: the paper's alpha sensitivity study uses CIFAR-10 IID only; sweep alpha on MNIST Dirichlet 0.3.
5. Participation count: the code draws Bernoulli participation, so the active count varies around 10. Test whether rounds to target change with a fixed 10 clients per round.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: SCAFFOLD (Karimireddy et al., ICML 2020, https://arxiv.org/abs/1910.06378), which corrects client drift with control variates and is a Table 2 comparison; FedProx (Li et al., MLSys 2020, https://arxiv.org/abs/1812.06127) is the proximal-only method. Both appear only as cited comparisons in the FedDyn paper; we did not read them, so whether any work runs candidate 1 is unchecked.

## Chosen hypothesis

Candidate 1, with candidate 2 logged as a secondary measure at no extra cost. Hypothesis: on MNIST with 100 clients, 10% participation and Dirichlet 0.3, the linear drift term is what makes FedDyn fast, so removing it (same alpha 0.01, same 50 epochs, plain server average) increases rounds to 97.2% test accuracy. Mechanism: under label skew each client's local optimum of loss plus proximal term is biased toward its own labels, and 50 epochs move each client close to that biased optimum; the linear term cancels the accumulated bias so local optima line up with the global stationary point. Outcomes that can be told apart: (a) ablation slower than FedDyn by more than the equivalence margin: supports the mechanism; (b) ablation within the margin: the speedup at these settings comes from local epochs and the proximal pull; (c) ablation faster: contradicts the mechanism at this scale.
