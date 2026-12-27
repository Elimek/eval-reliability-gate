# eval-reliability-gate

Offline fixture that checks whether an agent behaves reliably across repeated trials. It uses patterns from [awesome-evals](https://github.com/benchflow-ai/awesome-evals): pass@k, pass^k, separate true-positive and true-negative rates for an LLM judge, and grading by final state.

The trials and judge labels are synthetic. The gate thresholds are specific to this fixture. Python standard library only.

## Run

```bash
sh self_check.sh
```

See NOTES.md for results.
