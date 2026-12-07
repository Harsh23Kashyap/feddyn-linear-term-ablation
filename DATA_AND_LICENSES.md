# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this package | 2026-12-02 | MIT (LICENSE) | yes |
| FedDyn paper | https://arxiv.org/abs/2111.04263v2 | arXiv v2 | arXiv distribution license | no; numbers quoted from Table 2 |
| FedDyn reference code | https://github.com/alpemreacar/FedDyn | 48a19fac440ef079ce563da8e0c2896f8256fef9 | MIT | no; read, not copied |
| MNIST | https://pytorch.org/vision/stable/generated/torchvision.datasets.MNIST.html | four standard idx files, sha256 in FEASIBILITY.md | listed as a public dataset (Yann LeCun and Corinna Cortes); license terms not checked further | no; download it and set MNIST_DIR |
| Python packages | PyPI | torch 2.8.0, numpy 2.2.6, pytest 8.4.2 (environment/uv.lock) | their own licenses | no; installed by uv |
| Site build tools | npm | vite and typescript (website/package-lock.json) | MIT and Apache-2.0 | no; installed by npm ci |

results/ holds only our own run outputs (round logs, receipts, analysis JSON). No MNIST bytes are stored in it.
