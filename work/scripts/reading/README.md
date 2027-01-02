# Local review records for unallocated questions

[Purpose and limits](../../../plan/independent-reading.md) · [current state](../../../HANDOFF.md#next-step) · [evidence inventory](../../DATA.md#s3-preparation) · [later proof checks](../scoring/README.md#proof-metadata).

## Software checks

Use the project root and the existing Python 3.12.14 environment. Run these with only fictional handles and public inventory metadata.

```sh
python3 -I -B -m unittest discover -s work/scripts/reading
python3 -I -B work/scripts/reading/history_index.py --public
```

The tests cover all existing operation codes and a synthetic size illustration. They make no new benchmark questions, issue no study approvals and run no system. Neither command needs the private store. The public check requires the seven original tables to match the combined canonical index digest. A match says nothing about the continued existence of private files.

## Read-only recovery, original machine only

On the original protected machine, verify current authority from the original conversation, the exact reviewed remote SHA, branch, clean checkout and earlier procedures first. An authorized operator may use the following check. Supply the independently verified commit in `REVIEW_PIN`. Do not substitute an unverified checkout, another machine or a new reservation.

```sh
env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "$(command -v python3)" -I -B work/scripts/reading/history_index.py --local "$REVIEW_PIN"
```

The [wrapper](history_index.py) invokes only the seven established read-only index commands. It requires the earlier controller trees to match 37c9138, their Python sources to match Git and the original bindings to match the [inventory](../../DATA.md#private-proposal-preparation). Each existing controller verifies its own protected file and public revision bindings. Neither this wrapper nor its output contains the private data. No creation, repair or fallback on missing evidence. A mismatch or stop is unresolved. Preserve the store, disclose only the failure status and investigate access under the original rules. The [S2 seal](../../DATA.md#private-s2-workspace), earlier [visible source diagnostic](../../DATA.md#s3-preparation), [scorer verification](../../DATA.md#checkpoint-2d-local-audit) and [spending receipts](../../search/targeted/README.md#closed-receipts) remain separate.

## Review metadata, no actual review or files here

[reading.py](reading.py) is an in-memory consistency checker. It has no source reader, model, transfer, role creation, publishing or roster function. No live adapter or authoritative receipt writer is in this folder. It checks a future independent reader's supplied records. Use no actual case until the [access boundary](../../../plan/independent-reading.md#why-this-is-the-next-decision) is resolved.

* Keep every identifier, digest, trace and real object private, including dataclass internals. Use random opaque 64-character lowercase hexadecimal handles for identities and SHA-256 of the exact archived bytes for content. Never use a name or unsalted hash of a name as an identifier. A digest has no authority of its own.
* Outside the checker verify the real reviewer, role separation, restricted environment, source inventories, complete prior lineage, author and applicability flags. Declare the actual start type and whether the wording describes work. Use the supplied recipe plus every other applicable facet. Hold unrepresented operations for separate review. The code cannot detect an omitted party, role or facet without the reader. Recheck every underlying hash against original evidence. Do not self-certify.
* Before review, archive the value from `bind(context, drafts)` privately. It covers source order through the supplied source digests, the independent reader and access receipts, each exact request digest in order, proposal history, target, parties, evidence, operations and size eligibility. It is invariant to queue order. The record does not assign questions to splits. Use small batches to avoid disturbing unrelated cases. A changed input changes the binding. Preserve the original and never attach an old judgment to a new binding.
* After the initial source reading is independently recorded, `checks(draft, variant)` gives the applicable codes in order. Never present them in advance. They can reveal expected answer components or a possible gap. Zero is the primary phrasing. Include every proposed variant intended for consideration. Record one response per wording and applicable size, with each finding supported, rejected or unresolved. Grouped review of related versions is possible. Use distinct receipt and trace digests across all readings. Preserve the exact scoped decision record. Its compact UTF-8 JSON array contains the literal version `reading-receipt-v1`, batch, candidate, reader, size, zero-based wording index, trace digest and ordered list of criterion and finding pairs. No extra whitespace or newline. The checker recomputes the digest. The private controller must still confirm the separately archived original. Retain objections and report an unexamined dimension as unresolved. Missing checks are open. A missing-target review can address only the clarity and scope of the proposed target.
* `inspect(context, drafts, readings, expected_batch=...)` checks the independently archived binding, distinct author and reader handles, expected review dimensions, and flags repeated wording digests within this packet. Duplicate metadata, unknown operations and stale receipts raise an error. Preserve the evidence on error. The returned counts contain no IDs. Totals of problems can overlap. A mark count covers affected drafts, even if several wordings fail the same check. A missing response is separate from missing marks inside a received response. Review counts establish no source truth, supplier capacity, absence, system result or permission. Independently check receipt and trace duplication across batches. Check wording collisions across batches and through semantic reading separately.

The approved future roster and immutable trial accounting belong to [the original proof procedure](../../../plan/proof-checks.md). These counts cannot be imported as formal answers, omissions, key audits or receipt evidence.
