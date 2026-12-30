# 1. What should a buyer learn from existing comparisons?

**Version 2 · December 30, 2026.** The owner approved this targeted scope, start and a total of up to $0.05 from the practice budget for the seven public abstracts. The [original checkpoint](01-question-open.md#decision) stays paused in its own record. See the [amended goal](../plan/GOAL.md), [handoff](../HANDOFF.md#next-step) and [costs](README.md#money-and-time).

## Question

Which published comparisons and implementation choices should inform a fair replication on supplier records? A similar result elsewhere is useful. This targeted review cannot establish completeness, novelty, a winner or procurement performance.

## Prediction

Existing work should explain why both keyword and combined retrieval matter and where supplier matching may help. We expect evidence for accuracy on other tasks and limited evidence for first-year cost and cross-build consistency on procurement. Record contrary results.

## Test

### CP1A

Freeze seven distinct public papers, the five official implementations and a price calculation before paid screening. The evidence cutoff is the end of December 28, 2026 UTC. The five papers identify the methods under test. SpecsQA supplies real product records and BM25 Wins at Scale supplies a strong keyword comparison on synthetic enterprise records. Selection is deliberate, with no filtering by the direction of a result. Use these versions.

| System or comparison | Primary version | Official source revision |
|---|---|---|
| GraphRAG | [2404.16130v2](https://arxiv.org/abs/2404.16130v2) | [5faaaf4f5](https://github.com/microsoft/graphrag/tree/5faaaf4f5685fa2056fa8c3bf9342cb089f2942f) |
| HippoRAG 2 | [2502.14802v2](https://arxiv.org/abs/2502.14802v2) | [d5c832942](https://github.com/OSU-NLP-Group/HippoRAG/tree/d5c8329422e0a0b834a15874545cb6a74b4f9b26) |
| LinearRAG | [2510.10114v4](https://arxiv.org/abs/2510.10114v4) | [bcc94e66c](https://github.com/DEEP-PolyU/LinearRAG/tree/bcc94e66c221f798801255efba09311d6fbcd8d6) |
| Wikontic | [2026.eacl-long.388](https://aclanthology.org/2026.eacl-long.388/) | [6c72b6908](https://github.com/screemix/Wikontic/tree/6c72b6908f4dc02ae3ee689d7465d6eab7d12915) |
| Lightfoot | [2611.11010v4](https://arxiv.org/abs/2611.11010v4) | [fbba969e7](https://github.com/udayallu-ml/Lightfoot-GraphRAG/tree/fbba969e73eaeaf45e1e8a8ad33a96cfeadbb66d) |
| SpecsQA | [2026.findings-emnlp.1319](https://aclanthology.org/2026.findings-emnlp.1319/) | Context only |
| BM25 Wins at Scale | [2607.26497v3](https://arxiv.org/abs/2607.26497v3) | Context only |

Keep a dated manifest of IDs, source URLs, revision or venue, abstract fingerprints, repository commits and licence evidence. Resolve versions against primary sources. Use public articles and code only. No access to private evaluation materials. Allow an equivalent official URL for identical content. Log source failures and gaps. Check [TenderGraphRAG](https://doi.org/10.1109/ICCIA67866.2025.00035) as procurement context only. Flag limited access, with no eighth model input.

### CP1B

After 1A passes, submit only each of the seven public abstracts, with the same short extraction instructions, to `claude-haiku-5-5` at the official Anthropic Messages API. Use low effort, no temperature, tools, paid retrieval or prompt caching. Verify the model, tariff, authorization, account safeguards and working meter first. The cap includes failures. Reserve a conservative maximum before a send, debit metered use after each receipt and stop on unknown delivery or pricing. Never resubmit an accepted or uncertain request. One completed response per paper. On an explicit pre-inference rejection, correct the cause before a single further attempt within the same ceiling. Do not substitute another provider or buy credits.

Separately verify the full methods and results of all seven. For the five official repositories check pinned source, examples, dependencies, test coverage and licence. Distinguish reading code from running a framework. Record supplier relevance, data, method, controls including keyword, combined RAG and SQL, metrics, build and query workload, cost, repeated runs, limitations, source locations, discrepancies and what to reproduce. Record missing measures as unreported. An unreported measure is neither a failure nor a zero. Model output is a reading aid. Resolve every material discrepancy against primary sources and preserve failed attempts.

## Pass rule

- **1A** needs all seven identified abstracts and full papers, five identified implementations and licences, versioned sources, no missing core input, a metered plan within $0.05 and the practice forecast within $50. Report the 15% reserve separately. An overrun only after reserve goes to the owner before paid work.
- **1B** needs seven complete responses, seven independently checked records and five implementation audits. Every field must have evidence or an explicit limitation. A buyer and an engineer must be able to identify the controls, costs to measure, assumptions and limits on transfer. No unresolved gap may prevent a lawful, fair, reproducible or priced comparison. Uncertainty about measured speed and accuracy belongs to later tests. No paper scores count as local benchmark results.
- **Pause** for missing core evidence, a refusal or unresolved response, an unclear charge, a threatened ceiling, unsafe data handling or a material disagreement. Refer any change to the five, the study rules or limits to the owner. Preserve all other [goal stops](../plan/GOAL.md). Overlap alone never blocks the work.
- **Advance** only on a recorded pass with two independent checks and a separate goal-drift check. Keep the owner audits, locks and other project gates. Do not use the earlier inventory as proof for this narrower claim. Refresh related work before #6 and #10 without reopening the hidden test or repeating the paid calls.

## Evidence to retain

Keep only public references, hashes, a safe comparison, the reproduction procedure and measured totals in Git. Preserve abstracts, exact requests, responses, receipts and private reviews outside the versioned tree. Block repeat dispatch if the private ledger is missing after a launch. No completion deadline was set. Record elapsed time and actual cost.

<!-- LOCK LINE: the test from Question up to this line is fixed. -->

## Result

**1A v2 · December 30 UTC · $0.** The [manifest and pricing](../work/search/targeted/README.md#inventory-and-forecast) establish all seven distinct public abstracts and readable PDFs, the five repository revisions and licences, and the bounded price. Middle estimate with reserve $48.09 against $50. No coverage or completeness claim beyond this selection.

## Decision

**1A v2 passed.** Two independent reviews found the scope and forecast sufficient. The separate goal check found no drift. The historical first inventory remains paused. Proceed only under the approved 1B price and dispatch controls. The seven-paper review is unscored until checked against primary evidence.

### First dispatch

**1B · December 30 UTC · paused.** The seven free counts sum to 4,539 input tokens. One reply completed. A second reply ended at the 512-token limit mid-sentence. Two accepted calls total 1,167 input and 870 output tokens, or $0.0005517 at the standard tariff. Both costs are known. No automatic retry. This is an interrupted review and carries no claim about framework performance.

### Primary evidence at the pause

Seven full papers checked, five official implementations inspected without execution. The [evidence table](../work/search/targeted/evidence.md) records comparable figures within each paper, contrary evidence, costs, update and identity risks and missing supplier measures. The procurement lead remains abstract-only. Existing results support keeping keyword, combined retrieval and ordinary SQL. They cannot rank these systems on council suppliers. The proposed method remains untested.

**1B stays paused.** Two independent checks and a separate goal check support this interim status. Only one of seven complete screens. No exception to the dispatch rule has been applied. The two accepted requests used 5.258 seconds of call time. No further spending, no framework run and no advance to #2.

### Continuation decision

December 30 UTC. The owner authorized [one retry per confirmed cutoff](01-truncation.md), including the documented HippoRAG 2 cutoff. Preserve earlier receipts, pause and limits. The completed GraphRAG screen stands. The original locked text above remains intact.

### Screening complete

Seven complete candidate screens, one paid cutoff and zero unresolved deliveries. All eight [receipts](../work/search/targeted/README.md#closed-receipts) verified individually against the same ledger. The six additional responses cost $0.0014722, bringing the total to $0.0020239. Screening is closed. Final evidence review and the 1B decision follow separately.

### Evidence for the 1B decision

Seven usable screens matched to seven full papers, with qualifications [by source](../work/search/targeted/evidence.md#abstract-check). Five pinned static audits cover code, examples, dependencies, tests and licences. No supplier question or framework ran. The seven comparisons justify testing both search controls and an ordinary database. They give no supplier ranking or break-even estimate. The tender-specific lead remains abstract-only. The scope is a focused replication review and makes no claim of complete procurement coverage.

Settings differed for the six later calls. Five screens went over the suggested length. All addressed the required content. No call was replaced for style. The only replacement was for the verified incomplete output, and its cost is included. No model scores are used as evidence. Availability of CPU implementations, usage rights for downstream components, actual supplier record quality and measured local costs remain to be checked at their own gates. No paid request remains in progress.

### Final 1B decision

**Pass · December 30 UTC.** Seven complete screens, seven independently checked full papers and five pinned implementation audits satisfy the targeted scope. The lead verified the private receipts against the public totals. Both fresh independent checks covered the public results. A separate goal check found no drift. The remaining risks concern implementation and local measurements. No material evidence gap prevents moving to the design and data checks of #2.

Keep standalone keyword retrieval, combined retrieval with reranking and ordinary SQL. Study agent effects separately. Published results can inform the design but cannot rank the five on suppliers, validate the proposed method or establish a local return. Preserve the historic inventory pause and the earlier paid cutoff. No repeat screening.
