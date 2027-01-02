# Reading listed payments before any selection

Follow [the procedure](../../../plan/ledger-audit.md), [current authorization](../../../HANDOFF.md#next-step) and [inventory](../../DATA.md#supplier-and-payment-check). No external use. No other checkout may run a real attempt.

Two independent source readers use the [same definitions](interface.md) and [pinned versions](versions.json). The [gate](field_gate.py) isolates them and checks exact field structures, monthly arithmetic and the two record sizes. The [history](history.py) rechecks all four preceding reports and the protected source references. The [evidence program](evidence.py) privately joins the verified information. Only the controller knows the prior proposed value. No assignment or set of system inputs.

**Fictional tests from the repository root**

```sh
python3 -I -B -m unittest discover -s work/scripts/ledger_audit
env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$(command -v python3)" -I -B work/scripts/ledger_audit/ledger_once.py --synthetic
```

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Linux x86-64 and the [existing restrictions and licences](../../../plan/visible-evidence.md#sources-and-limits). The second command checks for the original layout and pins. All inputs are invented.

**Original machine only.** The [controller](ledger_once.py) has a one-use option for the designated independent operator. The lead supplies a verified reviewed full commit. No one should infer permission from this document. Failure after reservation or a prior result permanently closes that attempt. Only read-only recovery through the same environment as above with `--index` in place of `--synthetic` is available once all receipts exist. Compare every digest and commit to the inventory. Never read individual results into an agent, issue tracker, system prompt or tuning process. An index verifies files, never entitlement or source truth.
