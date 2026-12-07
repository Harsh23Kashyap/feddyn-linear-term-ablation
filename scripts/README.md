# scripts

- baseline_dev.py: the seed 0 reproduction (results/baseline/).
- run_extension.py: the sealed extension run, seeds 1 to 5, three methods (results/extension/).
- amend1_rerun.py: the one rerun allowed by AMENDMENT-1.md (results/extension-amendment-1/).
- analyze.py: the sealed analysis (paired D, median, sign test, verdict).
- rerun_clean.py: clean rerun of named method:seed pairs with caches off (results/rerun-clean/).

The run scripts are heavy (FedDyn takes several minutes per seed). The sealed files are listed in results/freeze.json.
