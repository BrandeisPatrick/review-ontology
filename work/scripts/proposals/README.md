# Source-bound candidate requests

Read [current authority](../../../HANDOFF.md#next-step), the [approved test](../../../checkpoints/02-questions-and-scoring.md#test), [method and limits](../../../plan/local-drafts.md), [roles](interface.md) and [private inventory](../../DATA.md#private-proposal-preparation) first. This prepares drafts only. No supplier allocation, test answer, AI validation, budget change or benchmark result follows.

* [isolate.py](isolate.py) checks the permitted projection, binds the approved role script, preloads the allowed modules and applies process restrictions before role code runs. The writer and [validator](validator.py) have different roles, separate pipes and separate processes. The private writer and its tests never enter Git. [Role hashes](roles.json) are required for preparation. A digest cannot establish source truth, good wording, exact coverage or secure storage.
* [admission.py](admission.py) checks access, visible anchor terms and periods, compares typed answers at all applicable sizes and checks additional official links. [summary.py](summary.py) reports aggregates. [fit.py](fit.py) considers disjoint resources and supplier constraints. [confirm.py](confirm.py) verifies the witness and re-solves an independent formulation. No chosen allocation leaves memory.
* [control.py](control.py) checks all versions and the original S2 seal. It records all returned proposals with three wordings, any rejections, initial checks and the exact input binding in protected local history. No writing code or proposal is accessible through the audit command. A resolver must still check each underlying evidence claim, role and wording before the first roster.

For development use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Linux libseccomp 2.6.0. Run `python3 -I -B -m unittest discover -s work/scripts/proposals -p 'test_*.py'` from the root. Those checks have only invented inputs. The private writer has separate invented tests. [fixture.py](fixture.py) contains only invented record structures.

The following isolated command prefix, executed from this project's root, is required for the trusted program.

```sh
umask 077
env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$(command -v python3)" -I -B work/scripts/proposals/control.py --synthetic
```

The flag shown uses invented records and requires the original local private writing program. For the **one prior-authorized real preparation only**, the operator replaces the final flag with `--once REVIEWED_COMMIT`. Verify the handoff and lock rules, exact clean branch and commit and absence of previous runs first. The protected directory is exclusive. A missing folder on a clone cannot authorize a repeat. Stop on any exception or missing evidence and preserve partial history. The [one-attempt scope](../../../plan/local-drafts.md#controls-before-reading-records) governs.

For recovery on the original machine, use the same prefix with `--index` only. Match the receipt hashes to the recorded inventory. It reads protected bytes and verifies recorded bindings to the original commit without exposing or regenerating questions. It never reruns the writers, solver, scoring, previous diagnostics or external calls. Do not print the private files or send them to an AI service.
