---
schema_version: 4
id: arxiv-2603.28052
title: "Meta-Harness: End-to-End Optimization of Model Harnesses"
year: 2026
authors: [Yoonho Lee, Roshen Nair, Qizheng Zhang, Kangwook Lee, Omar Khattab, Chelsea Finn]
topics: []
source:
  version: v1
  url: https://arxiv.org/pdf/2603.28052v1
sources:
  S1: "Sections 1-3, pp. 1-5; Figure 2 and Algorithm 1"
  S2: "Section 4.1, pp. 5-7; Tables 2-4"
  S3: "Section 4.1, pp. 7-8; Table 5"
  S4: "Section 4.2, p. 8; Table 6; Appendix B.2, pp. 19-21"
  S5: "Section 4.3, p. 9; Table 7"
  S6: "Appendix A, pp. 15-17; Table 8"
  S7: "Appendix B.1, pp. 18-20; Figures 5-6 and Table 9"
  S8: "Appendix B.3, pp. 21-22; Figure 9"
  S9: "Section 5, p. 10; Appendix D, pp. 24-25"
relationships:
  - paper: arxiv-2601.11868
    type: uses
    reason: Uses Terminal-Bench 2.0's 89 command-line tasks for both harness search and final evaluation.
---

# Meta-Harness: End-to-End Optimization of Model Harnesses

## Overview

A language model's **harness** is the surrounding code that decides what information to store, retrieve, and show to the model. Meta-Harness uses a coding agent to propose changes to that code, tests the resulting programs, and lets the agent inspect past code, scores, and detailed run logs before trying again. This is a search over the surrounding program, not training the model's weights. [S1]

Across three text-classification datasets, the selected harness averaged **48.6% test accuracy**, versus **40.9%** for Agentic Context Engineering (ACE), a human-designed context-management system. Average additional model input was 11.4K versus 50.8K tokens (pieces of text), respectively; those figures are not the total cost of searching for a harness. [S2]

## What

The inputs are a target model, one or more starting harnesses, tasks with a way to score their outcomes, a coding-agent proposer, and a search budget. A candidate harness may change retrieval, prompts, memory updates, or other control logic around the target model. The output is a set of evaluated programs trading task performance against costs such as context size; an engineer can select a suitable program and test it separately. The authors also apply the procedure to math retrieval and terminal agents. [S1] [S4] [S5]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Task harness | The program that supplies context to a target model and updates state during a task. [S1] | It is the code being optimized, not the model itself. |
| Proposer | A coding agent that reads earlier artifacts and writes candidate harnesses. [S1] | Its search role differs from the target model's task role, even if both use the same underlying model. [S5] |
| Execution trace | A record of a run, including prompts, tool calls, outputs, and state updates. [S1] | A trace can show where a failure arose, whereas a single score only reports the outcome. |
| Search set and test set | Tasks used to guide proposals, versus tasks reserved for final evaluation. [S1] | A result on unseen tasks is a different claim from improvement on the search tasks; the TerminalBench experiment reuses its tasks. [S5] |
| Pareto frontier | Evaluated candidates for which no other evaluated candidate is at least as accurate and no more costly, with a strict improvement on one of those measures. [S1] | The frontier offers observed trade-offs, not a guarantee of the best possible program. |

## Why

**Why solve this problem?** A retrieval or prompt decision can affect many later model actions. An engineer seeing only a poor final score may not know which earlier decision caused the failure. [S1]

**What did prior work do?** ACE uses reflection to curate a context memory. OpenEvolve searches over programs using a structured history of candidates and scores. These methods address context design or program search, but the compared OpenEvolve setup does not give its proposer the full raw execution history available to Meta-Harness. [S1] [S2]

**What does Meta-Harness do differently, and why?** It keeps previous code, scores, and traces in a filesystem and lets the proposer search for relevant details rather than forcing every log into one prompt or a fixed summary. In the paper's settings, one evaluation can produce up to 10 million tokens of diagnostic logs. The agent can inspect selected evidence to choose edits, at the cost of running and storing many candidate evaluations. [S1] [S9]

## When

An engineer building a classifier that receives labeled examples over time could use this approach to search for a better way to retrieve examples and assemble prompts. It is useful when there is a repeatable task scorer and enough compute to evaluate many alternatives. The authors used Claude Code with Opus 4.6 as the proposer; they did not establish that other proposers work as well. A typical run in the paper evaluates roughly 60 harnesses over 20 iterations, so check the total search and deployment costs separately. [S1] [S9]

For TerminalBench-2, the authors used the **same 89 tasks** for search and final evaluation. They inspected candidates and used string-matching audits for task-specific leakage, but that is not an evaluation on unseen terminal tasks. Check a selected harness on independent tasks and deployment constraints before treating a benchmark gain as generalization. [S5]

## How

![A coding agent proposes harness code, evaluates the harness with a model on tasks, and stores the code, traces, and scores in a filesystem for later iterations.](arxiv-2603.28052.png)

*[Figure 2, p. 2](https://arxiv.org/pdf/2603.28052v1#page=2), Lee et al., Meta-Harness ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); cropped): "Meta-Harness search loop. (1) An agent reads a filesystem containing all prior candidates' source code, execution traces, and scores, and proposes a new harness. (2) We evaluate the proposed harness on evaluation tasks. (3) All logs (proposed code, reasoning traces, evaluation scores) are stored in the filesystem in a new directory, and the loop repeats." The arrows show the repeated search loop. [S1]*

1. **Set up the search.** Provide a fixed target model, initial harnesses, representative search tasks, a score, and the permitted code interface. Evaluate the starting harnesses and save their code, scores, and traces. [S1]
2. **Inspect and propose.** The coding agent uses ordinary file operations to read whichever prior candidates or traces seem useful, then writes one or more candidate programs. It does not have to read all history at once or select a predetermined parent. [S1]
3. **Validate and evaluate.** Reject candidates that do not meet the interface before expensive task evaluations. Run each valid candidate with the target model on the search tasks, then save its code and results for subsequent proposals. [S1] [S9]
4. **Select and check.** Repeat for the allotted budget and retain the observed performance-cost frontier. When a separate test set is available, evaluate selected candidates on that set without exposing its results to the proposer during search. [S1] [S5]

## Worked Example

**Paper example:** In one TerminalBench search, the starting Terminus-KIRA harness scored 64.4%. Two candidates scored 58.9% and 57.8%; both combined different structural changes with a changed prompt. After inspecting earlier code and traces, the proposer hypothesized that the shared prompt change contributed to the regressions. It restored the original prompt while keeping a marker-stripping and loop-breaking fix; that candidate scored 63.3%. The observation supports a hypothesis, not proof that the prompt alone caused the earlier losses. [S6]

Later, the proposer added an environment snapshot before the first model call instead of changing the completion loop; the paper identifies this as the best candidate in that search run. For an illustrative task to build a Python program, the snapshot might add the working-directory listing and installed Python version to the task instruction. That gives the agent information it could otherwise have to find, but it does not itself solve the task or guarantee a pass. [S6] [S8]

## Differentiators

- **Trace access versus compressed feedback:** On the classification search set, full trace access produced 50.0% median and 56.7% best candidate accuracy. Scores plus code alone produced 34.6% and 41.3%; scores, code, and summaries produced 34.9% and 38.7%. These are search-set results, not the held-out scores in the overview. [S2]
- **The search outputs a procedure:** The selected classification program lists valid labels and retrieves a relevant stored example per known label plus nearby examples with different labels for one prompt. This label-primed program is one discovered harness, not a required step of the general search algorithm. On nine classification datasets not used during search, it averaged 73.1% versus ACE's 70.2%. [S3] [S7]
- **Math transfer has a model-split caveat:** On 200 unseen math problems, the discovered retrieval program improved mean accuracy from 34.1% without retrieval to 38.8% across five models. The abstract calls all five models held out, but Section 4.2 says GPT-OSS-20B was used to select the harness during search; only the other four models were unseen during search. [S4]
- **Terminal results are benchmark-specific:** The paper reports 76.4% versus the leaderboard's 74.7% for Terminus-KIRA with Opus 4.6, and 37.6% versus 35.5% for Goose with Haiku 4.5. These are the paper's reported results on the reused 89 tasks, not current leaderboard claims or held-out-task results. [S5]

## Relationships

- **Uses** [Terminal-Bench](arxiv-2601.11868.md): Meta-Harness searches for and evaluates terminal-agent harnesses using Terminal-Bench 2.0's 89 tasks. [S5]

## Source Locators

- S1: Sections 1-3, pp. 1-5; Figure 2 and Algorithm 1
- S2: Section 4.1, pp. 5-7; Tables 2-4
- S3: Section 4.1, pp. 7-8; Table 5
- S4: Section 4.2, p. 8; Table 6; Appendix B.2, pp. 19-21
- S5: Section 4.3, p. 9; Table 7
- S6: Appendix A, pp. 15-17; Table 8
- S7: Appendix B.1, pp. 18-20; Figures 5-6 and Table 9
- S8: Appendix B.3, pp. 21-22; Figure 9
- S9: Section 5, p. 10; Appendix D, pp. 24-25

## FAQ
