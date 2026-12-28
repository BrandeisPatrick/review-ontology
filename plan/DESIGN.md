# Design: how the test is built

For the agent who builds it. **Nothing on this page has been built, except the scripts that make the draft records.** Why we do it this way stands in [PLAN.md](PLAN.md). How answers are scored stands in [scoring.md](scoring.md).

## The whole test in one picture

```mermaid
flowchart TD
  R["2,717 records<br/>one text each"] --> F["Five frameworks<br/>and our own"]
  R --> O["Opponents:<br/>keyword, combined, database"]
  Q["200 hidden questions<br/>private"] --> F
  Q --> O
  G["One gateway:<br/>counts every AI call"] --- F
  G --- O
  F --> A["Answers and exported graphs"]
  O --> A
  K["Answer key<br/>private"] --> S["One scoring program"]
  A --> S
  S --> V["Verdicts, costs, hops,<br/>same answer"]
  V --> P["Report"]
```

## Steps

Do them in this order. A step is done only when its last column is true.

| No. | Step | Goes in | Comes out | Done when |
|---|---|---|---|---|
| 0 | **Owner's yes** | `GOAL-PROPOSED.md` | `GOAL.md` with date and words | The owner approved in the main chat |
| 1 | Finish the search | Search strings in `notes/v2/12-frameworks.md` | Updated list of frameworks and counts | 3 failed strings, 401 uncollected hits, about 410 unread titles and conference lists are done |
| 2 | Clean the records | Draft records | `records.jsonl`, frozen, with a checksum | Leftover e-mail addresses and phone numbers gone; about 160 names checked for private persons; sister firms left out |
| 3 | Questions and key | Records, official company numbers | 60 practice and 200 hidden questions with proofs (private) | A helper who has not seen the key answers all 200; at most 2% wrong; the owner checked 20 |
| 4 | Gateway and scoring program | `scoring.md` | Code and 30 hand-made cases | All 30 cases score as expected |
| 5 | One adapter for each system | Framework code, fixed versions | Same four commands for all (below) | Each runs on 30 records and 10 questions; real cost and speed known |
| 6 | Practice round | 1,242 records, 60 questions | First picture, measured noise, forecast | At most $50 spent; stop rules checked; first two critics have read it |
| 7 | Freeze | All settings, our own framework | A tagged commit | Nothing changes after this |
| 8 | Main test | 2,717 records, 200 hidden questions | Answers, graphs, costs | 3 builds each, Wikontic probably 1; one update of 7% new records |
| 9 | Cross-checks | DeepSeek; 353 made-up e-mails | "Confirmed" or "not confirmed" | Both are scored |
| 10 | AI agent extra | Finished graphs | Two pages | **Only if the owner said yes to it** |
| 11 | Report | All results | Text for business readers | Two critics back it, then the owner says yes |

The start check (step 5) is the first step that costs money. Before step 8, the forecast with a reserve of 15% must fit under $250. The cuts, if it does not, stand in PLAN.md, section 6.

## One adapter for each system

Every framework and every opponent gets a small wrapper with the same four commands, so that the test treats all alike.

| Command | Does |
|---|---|
| `build(records, out)` | Makes the graph or index |
| `add(records, out)` | Adds new records (for the update cost) |
| `ask(question, out)` | One pass, one answer. Returns the answer and the material that the AI was given |
| `export(out)` | Writes the graph as things and links, each with the records it came from. Not for opponents |

## Files

| File | One line holds | Where |
|---|---|---|
| `records.jsonl` | `id`, `part` (which source), `text`, `tok`, `hidden_numbers` (official company numbers; **never shown to any system**) | Draft: private data set |
| `questions.jsonl` | `id`, `kind`, `text`, `start` (the thing meant), `needed_records`, `needed_values`, `answer`, `accepted`, `proof` | Private only |
| `answers.jsonl` | `system`, `build` (A, B, C), `try` (1, 2, 3), `question`, `answer`, `evidence` | Private until the test is over |
| `graph_things.jsonl`, `graph_links.jsonl` | Name, type, `records` | After the test |
| `calls.jsonl` | `system`, `step`, `model`, tokens in and out, seconds, failed or not | After the test |

## Fixed versions

| System | Version | Licence |
|---|---|---|
| GraphRAG | 3.3.0, installed as the package `graphrag` | MIT |
| HippoRAG 2 | github.com/OSU-NLP-Group/HippoRAG at `d5c8329` | MIT |
| LinearRAG | github.com/DEEP-PolyU/LinearRAG at `bcc94e6` | GPL-3.0 |
| Wikontic | github.com/screemix/Wikontic at `6c72b69` | MIT |
| Lightfoot | github.com/udayallu-ml/Lightfoot-GraphRAG at `fbba969` | MIT |
| Reserve: RAGU | github.com/RaguTeam/RAGU at `abd3f29` | MIT |
| Reserve: LightRAG | Package version to be fixed at step 5 | MIT |

Main AI model: Claude Haiku 5.5. Second maker: DeepSeek. Machine: 4 processor cores, 15 GB of memory, no graphics card.

## Make the draft records again

Scripts are in `scripts/v2_data/`; what each source is and its licence stands in `notes/v2/16-data.md`. Order: the `pull_*.py` scripts, `build_corpus.py`, `measure_corpus.py`, `count_supply.py`. The first lines of each script say how to run it. `measure_corpus.py` still puts the sister firms into size M (3,358 texts); leave out the part `slavery_sister` to get the main set of 2,717. The finished draft is also in the private data set, so there is no need to download everything again.

## Traps we already know

| Trap | What to do |
|---|---|
| Saved AI replies make every repeat look perfectly consistent | Clear or switch off each framework's reply cache before a repeat |
| Claude Haiku 5.5 refuses a randomness setting ("temperature"); LinearRAG's code sends 0 | The gateway takes it out for all |
| Claude Haiku 5.5 costs five times more above 100,000 word pieces | Cap Wikontic at 90,000 per question |
| Lightfoot's code calls one AI service directly | Point it to the gateway |
| Wikontic's advised database needs Docker, which does not run here | Use its built-in memory mode |
| Wikontic may need over 8 hours for one build | Build in parts and join them; call it "modified Wikontic" |
| The council renamed its columns in some quarters | `build_corpus.py` matches names whatever their spelling. Check every quarter |
| A wide phone filter once wiped money amounts | Only UK phone numbers are removed. Test the filter after each change |
| "Trafford Council" links everything to everything | Things found in over 2% of all records do not count as a way through |
