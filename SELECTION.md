# Paper selection

Quick depth: 2 candidates shortlisted from the lab code page (https://sites.bu.edu/data/code-4/) and the lab's federated learning post. The first candidate passed the feasibility gate, so the second was checked for authorship and license only.

## Candidate 1: Federated Learning Based on Dynamic Regularization (FedDyn)

- Venue and year: ICLR 2021; arXiv 2111.04263v2 is the "Slightly extended version of ICLR 2021 Paper" (arXiv comment).
- Authors: Durmus Alp Emre Acar (Boston University), Yue Zhao, Ramon Matas Navarro, Matthew Mattina, Paul N. Whatmough (all Arm ML Research Lab), Venkatesh Saligrama (Boston University). Saligrama is author 6 of 6 (last, senior author). Verified from the author block of main.tex in the arXiv source bundle.
- Open access: https://arxiv.org/abs/2111.04263 (PDF https://arxiv.org/pdf/2111.04263v2, 43 pages).
- Code: https://github.com/alpemreacar/FedDyn, commit 48a19fac440ef079ce563da8e0c2896f8256fef9, MIT License (LICENSE.md read, "Copyright (c) 2021 alpemreacar"). The paper links this repository as its code.
- Data: MNIST via torchvision download (public; the repository loads it with torchvision.datasets.MNIST). A synthetic logistic dataset is generated in code (utils_dataset.py, generate_syn_logistic).
- Feasibility gate:
  - Authorship: pass (last author, BU affiliation in the paper).
  - Access: pass (arXiv PDF and source).
  - Artifact: pass (pip-installable PyTorch code, MIT, pure Python).
  - Data: pass (MNIST, public).
  - Compute fit: pass at reduced rounds. Target result is Table 2, MNIST, 100 devices, 10% participation, Dirichlet 0.3: rounds to 97.2% test accuracy, FedDyn 37 vs FedAvg 76 (2.1x); to 98.2%, FedDyn 90 vs FedAvg 428. The model is a 784-200-200-10 MLP (about 199k parameters). Estimate, not measured: FedDyn runs 10 clients x 50 local epochs x 12 batches of 50 per round, about 6,000 SGD steps per round, so 60 rounds is roughly 6 to 10 minutes on a laptop CPU; FedAvg at 10 epochs is about 1,200 steps per round. The 97.2% target fits in one run under 15 minutes per method pair; the 98.2% target (FedAvg 428 rounds) does not and stays unrun.
  - Scale: the 97.2% row tests the same claim (fewer rounds to target accuracy under label skew) at a round count that fits.
  - No GPU, no compile step, no wall-clock timing claim (the metric is rounds, which is hardware independent).
- Substance scores: scientific value 24/30 (widely used FL baseline, clear mechanism), centrality 22/25 (lab's own code, senior author, matches the lab's stated "Federated training for heterogenous devices and data" interest), headroom 14/20 (sensitivity to alpha and to the code's choice of reporting the averaged active-client model can be tested), scale invariance 12/15 (rounds-to-target is defined at any round budget), application and fit 8/10. Total 80/100.

## Candidate 2: Feature-Budgeted Random Forest (ICML 2015)

- Authors: Feng Nan, Joseph Wang, Venkatesh Saligrama (all Boston University at the time, per the lab code page and the repository README citation block). Saligrama is author 3 of 3.
- Code: https://github.com/fnan/FeatureBudgetedRandomForest, MIT License (LICENSE read, "Copyright (c) 2015 Feng Nan").
- Feasibility gate: not evaluated further (time box; candidate 1 passed first). Language, data and run time were not checked.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Federated Learning Based on Dynamic Regularization (Acar et al., ICLR 2021, arXiv 2111.04263v2). It passed every gate item with MIT code, public MNIST data and a primary comparison (Table 2, MNIST, 10% participation, Dirichlet 0.3, 97.2% target) estimated to fit in under 15 minutes per run on a CPU.
