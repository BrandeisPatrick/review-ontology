---
name: "research"
description: "Use for research planning, checkpoint review and long-running autonomous research. Start with low-cost evidence, work through authorized steps, save progress and obtain independent reviews."
---

# Research

Follow the stages below. Work autonomously for as long as useful work remains within the owner's authorization. The project rules and current hold in [AGENTS.md](../../../AGENTS.md) and [HANDOFF.md](../../../HANDOFF.md#next-step) take precedence. Planning, review and a checkpoint pass never grant permission to run or spend.

## Run a long research session

1. **Recover the state.** At startup, after interruption or when context is shortened, reread the goal, current checkpoint, handoff and latest log entries. Verify permissions, remaining time, attempts and money. Check saved outputs and active jobs before restarting anything. Resolve any uncertain job or charge before retrying it.
2. **Work in verifiable steps.** Choose the next step that reduces uncertainty. Do it, check the output against the fixed rules and record what changed. Continue without waiting for routine approval. While an authorized job runs, check its progress and cost at reasonable intervals and do independent work already in scope.
3. **Recover from failures.** Diagnose each failed attempt. Try a permitted alternative if it could resolve the problem within the remaining limits. Record why it changed. Keep the required method, data and evaluation fixed. Never repeat a failed approach indefinitely or treat an interrupted attempt as a verdict.
4. **Save progress.** After each meaningful result or failure and before a long wait or handoff, update the journal and handoff together. Record what is verified, where the evidence is, what is pending or running, costs and limits remaining, and the next safe action. Keep sensitive evidence and review notes private.
5. **Finish or pause deliberately.** Complete required independent reviews and report the result. Continue only where permission already covers the next step. Stop affected work at a hold, a stop rule, a safety or privacy issue, an exhausted limit or a decision reserved for the owner. Flag urgent risks immediately. If blocked, give the owner the evidence, one recommendation and the decision needed. Finish any other permitted work.

## Start with the lowest-cost valid method

- Always begin with the least expensive method that can answer the immediate question. Use existing evidence and $0 checks first, then an inexpensive baseline or pilot on permitted development data.
- Reserve costly models, larger runs, training and rentals for later checkpoints. Define in advance what evidence will show the framework and evaluation are ready, what question remains and how the more expensive method could change the decision.
- Before moving up in cost, verify that evidence, estimate the additional cost including retries, confirm the remaining budget and obtain required approvals. Skip optional upgrades if the cheaper evidence already settles the question under the approved rules.
- Preserve the approved question, controls, sample, scoring, stop rules and sealed test. If the claim requires an expensive method, use cheaper checks only to establish feasibility. Report the claim as untested until the required method runs under authorization. Follow stricter project holds and review requirements.

## One topic, one main session at a time

- Keep one main session per topic through the authorized work. Prepare a reproducible handoff after every checkpoint as section 6 describes. Launch no successor without permission.
- The main session may launch sub-sessions or subagents for parts of the work. They report back to it, and it keeps `GOAL.md`, the log and all results together.
- Never let two main sessions work on the same topic at once, and don't mix two topics in one. If a new topic comes up, note it and tell the human that it needs a session of its own.
- Only the main session talks to the human.

## Where the work lives

- Give each paper its own repository for code, data, experiments, `GOAL.md` and the log. Keep it private unless the human says otherwise.
- Lay out every repository the same way, so that an agent that knows one can pick up any of them. Never put a folder inside these folders, except under `work/` where the code needs it:

```
research-repo/
├─ README.md     what this is
├─ AGENTS.md     rules for agents, with the drift rules
├─ HANDOFF.md    where we are, what comes next
├─ plan/
│  ├─ GOAL.md    locked, with the human's words and the date
│  └─ DESIGN.md  data, metrics, cost
├─ checkpoints/  one page each, different for every paper
├─ log/          only add, never edit
│  ├─ journal.md    what was done each day, what surprised us
│  ├─ runs.md       one line per run: settings, version, seed, cost, result
│  └─ decisions.md  old, new, why, who decided
├─ work/         code and data
└─ paper/        draft and sources
```

- Keep each fact in one place only and point to it from elsewhere. A new agent reads `AGENTS.md`, `HANDOFF.md`, `plan/GOAL.md` and its one checkpoint page before it starts.
- Put the manuscript in the human's manuscripts repository, in a folder of its own, and follow that repository's `AGENTS.md`.
- If the manuscripts repository is public, uploading there publishes the paper. Show the human the finished manuscript and get a yes before the first upload. Work on a branch, and leave `main` and pull requests for the human's yes.
- Never put private answers, credentials or review notes in a public repository.

## 1. Understand the aim

- Restate the human's aim in one or two plain sentences: the question, and what a good result would let them do.
- Look first at what already exists: their repository, notes, earlier results and dropped ideas. Don't repeat settled work.
- Name the audience. Unless the human says otherwise, it is an academic one, and the bar is a conference paper or a workshop oral. Some projects are for another audience, such as business readers.

## 2. Check the current state of research

- Search for the latest progress before you propose anything. Include work from the last few months, and note the date of your search.
- Read the papers you rely on, not only their abstracts. Record a link, the main result and its limits for each.
- Name the closest existing work and say exactly what it leaves open. If the idea has been done, say so.
- Never call an idea new without this search.

## 3. Propose

Write an extensive plan that opens with one concise page: what will be done, budget, data size and the exact methods. Look for outside data and research, not only the human's own data. Below the first page, give the details:

- The question, and why it is still open after the search.
- The latest idea you recommend, with one or two alternatives and why you ranked them lower.
- The audience and where the work would go, such as a conference, a workshop oral or a business report.
- The experiment: data, models, baselines, measures and sample size.
- What result would support the idea, and what result would end it. Set both before running anything.
- The checkpoints of this paper, defined case by case as a real lab would. Each settles one scientific question that the next one depends on. Don't reuse a generic list.
- Cost, compute, time needed from the human, and the main risks.

## 4. Human review (required)

First have two independent critics check the plan as section 7 says, and fix what is valid. Then stop here. Show the plan with the critics' main points and ask for approval. Run no experiment and lock no goal until the human approves in their own words. If they ask for changes, revise and ask again.

## 5. Lock the goal

- Write the approved goal to `GOAL.md`: the question, audience, scope, success and stop criteria, budget and the approval date.
- This is the ultimate goal. Only the human can change it.
- Put these drift rules in `AGENTS.md`:
  - Never change the question, a pass rule, the data that counts or the budget without the human's yes. Steps and tools may change, with the reason in `log/decisions.md`.
  - If work can go on only by changing one of those, stop and ask. On a yes, write a new version of the goal and keep the old one. On a no, go back to the old one.
  - Results seen before a goal change count only as hints, never as proof.
  - The agent that did the work never judges its own drift. A fresh agent that sees only the goal and the result says whether it still answers the same question.
- Where it runs for free, add an automatic check to the repository that flags any edit to a locked page.
- Reread `GOAL.md` when you start work, before each checkpoint and after any context reset. For each new piece of work, ask whether it serves the goal. If it doesn't, leave it out and list it under later ideas.

## 6. Do the research and produce results

- Work toward real results, one checkpoint at a time. Each checkpoint page holds the question, the prediction, the test, the pass rule, the result, the decision (go on, change or stop) and the next step. Write the prediction and the pass rule before the run.
- Keep the dated log in `log/`, with settings, versions and seeds, so that someone else can repeat every run. Only add to it: a mistake gets a new line that corrects it. Failed runs get a line like any other.
- Report failed and null results as they are. Don't change a threshold after seeing the data.
- Keep exploratory findings apart from the tests that were planned.

### Hand off after every checkpoint

Always prepare the record. Where the project requires a fresh session, wait for permission to transfer control and start the next checkpoint. During a hold, only the documentation step applies.

1. The session that closes a checkpoint rewrites `HANDOFF.md`: where we are with a link to the proof, the first next step, what not to do and what waits for the human, traps that cost time, what is still running and what it costs, and which access is needed, by name only and never with a key.
2. A fresh session reads only the repository, not the chat, and says back the goal, the status, the next step and the limits.
3. If the new session understands the handoff, transfer control once and retire the old session. Start the next checkpoint only after verifying its approvals and lock. Otherwise fix the files before trying the handoff again.
4. If permission is missing, remain on hold. If an authorized transfer needs the human's help, give them one line to start it with.

## 7. Independent review at every critical checkpoint

Critical checkpoints are: the plan before the human sees it, the experiment design before it runs, the first results, any main claim, and the final write-up.

At each one:

1. Launch at least two independent reviewers as fresh subagents with zero context. Give them only `GOAL.md` and the work under review, not your opinion or this conversation. Don't show one reviewer another's comments.
2. Have each critic first name the paper type (review, benchmark, method or report). They study strong papers of that type and the target venue's rules, then judge whether the idea suits a conference or a workshop oral. For a review paper, check that the venue takes reviews: arXiv's computer science section wants proof that a journal or conference accepted it, and a workshop doesn't count.
   Then ask each to check: does the work still serve the goal, is the method sound, do the numbers support the claim, what is missing, and is it clear to someone who knows nothing about it?
   Tell each reviewer which audience to review for, as `GOAL.md` names it:
   - **Default, conference and workshop oral:** review as a program committee member would. Judge novelty against the latest work, soundness, evidence, clarity and whether it deserves an oral.
   - **Business:** review as a decision maker and as a practitioner. Judge whether it answers a real business question, holds up on messy real data, shows cost, effort and value, and gives advice they can act on. Don't mark it down for low academic novelty. The method and numbers must still be sound.
   - **Another audience:** write down what that reader needs and how they would judge the work, then review against that.
3. Have each reviewer mark every finding as critical or not, and say whether it needs human attention.
4. Fix what is valid, and write down why you rejected the rest. Review again after a major fix.

If independent critics are unavailable, disclose the gap and pause the required review. A self-check cannot clear it.

## 8. When to bring in the human

Honor every project approval and stop rule. Also bring in the human for critical issues such as these.

- The work has moved away from `GOAL.md`, or can only go on by changing the question, scope or success criteria.
- A result or a new paper makes the goal pointless or already answered.
- A stop criterion has been met.

Always ask before you spend money beyond the approved budget, publish, contact people or do something that can't be undone. This is separate from goal drift.

Decide everything else yourself, log it and keep going.

When you ask, give the decision needed, your recommendation and what happens with each answer.

## 9. Write every message for a reader with zero context

The human may open the chat after days away and read only the last message. End every turn with a message that makes sense alone:

- Start with the result or the decision needed, in one plain sentence.
- Say what the project is in a few words, where it stands and what comes next.
- Say whether anything is needed from the human.
- Explain or avoid special terms, file names and shorthand.
- Keep it short, and say how sure you are.
