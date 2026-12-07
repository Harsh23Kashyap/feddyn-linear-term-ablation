# validate

- validate_extension.py: independent validator. It imports nothing from src/ or scripts/, reads raw receipts and progress files, recomputes every round count, D, the median, the sign test and both verdicts, and runs 5 planted corruptions. `python3 -B validate/validate_extension.py --dry` prints the result without writing; without --dry it creates results/extension-validation.json and refuses to overwrite it.
- compare_rerun.py: compares results/rerun-clean/ with the original runs and creates results/rerun.json (exclusive create; a later comparison needs a new file name).
