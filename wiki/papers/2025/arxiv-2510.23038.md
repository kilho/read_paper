---
schema_version: 4
id: arxiv-2510.23038
title: "Incentivizing Agentic Reasoning in LLM Judges via Tool-Integrated Reinforcement Learning"
year: 2025
authors: [Ran Xu, Jingjing Chen, Jiayu Ye, Yu Wu, Jun Yan, Carl Yang, Hongkun Yu]
topics: []
source:
  version: v2
  url: https://arxiv.org/pdf/2510.23038v2
sources:
  S1: "§1–3 (motivation, prior work, and judgment setup), pp. 1–4; Figure 1; footnote 1, p. 3"
  S2: "§4.1–4.2 (training data, tool-integrated RL, and rewards), pp. 4–6; equations 2–3; Appendix C, Table 6, p. 22"
  S3: "§4.3 (Distill and Zero training), pp. 6–7; Figure 2"
  S4: "§5.1–5.3 (setup, main results, and ablations), pp. 7–10; Tables 1–2; Figures 3–6; Appendix B, Table 5, pp. 20–21; Appendix D, pp. 22–23; §6 (conclusion), p. 12"
  S5: "§5.5 (code-error analysis and IFEval case study), pp. 10–11; Tables 3–4"
  S6: "Appendix F (training-cost estimates and recommendations), pp. 23–24; Table 8"
  S7: "§5.4 (best-of-N evaluation), p. 10; Figure 4(b); Appendix E, p. 23; Table 7"
  S8: "Appendix A (judge prompt templates with and without tools), pp. 18–20; Figures 7–12"
relationships:
  - paper: arxiv-2508.19201
    type: related_to
    reason: "TIR-Judge cites Understanding Tool-Integrated Reasoning (Lin and Xu, 2025) as theoretical analysis of why tool-integrated reasoning helps; TIR-Judge applies tool-integrated RL to judging responses rather than solving math problems."
---

# Incentivizing Agentic Reasoning in LLM Judges via Tool-Integrated Reinforcement Learning

## Overview

The paper introduces **TIR-Judge**, a way to train a language model to act as a **judge**: a model that reads a user's request and one or more candidate answers written by other models, then scores the answers or says which one is best. What makes TIR-Judge different from most judges is that it can **write and run small Python programs while it is judging**. If a request says "write at least 350 words" or "use capital letters only", the judge does not have to estimate by eye; it can run `len(response.split())` or `response == response.upper()`, read the exact result, and then decide. [S1]

The paper's main point is not only that the judge *has* a Python tool, but that the judge is **trained with reinforcement learning (RL) while using that tool**, so it learns when code is worth writing, how to write checks that run, and how to fold the results into a verdict. The authors show that simply giving an untrained model the same tool helps little or even hurts, whereas the trained judges improve on most of the seven judging benchmarks they test. [S1] [S4]

TIR-Judge is an **evaluation model, not an answer generator and not a reference-answer checker**. It never sees the correct answer for the case it is judging; it must work out quality from the request and the candidates alone. That separates it from "verifiers" that compare a response with a known solution. [S1] The paper trains two families on Qwen3 backbones (4B and 8B parameters): **TIR-Judge-Distill**, which first copies example judgments from a stronger teacher model, and **TIR-Judge-Zero**, which skips the teacher and improves by repeatedly learning from its own successful attempts. [S3] [S4]

## What

**What goes in.** A user prompt plus candidate responses. The judge handles three formats: [S1] [S8]

- **Pointwise:** one response; the judge writes a score from 1 to 10 inside `<score>…</score>` tags.
- **Pairwise:** two responses, labelled A and B; the judge writes `<preference>A</preference>` or `<preference>B</preference>`.
- **Listwise:** more than two responses; the judge names the single best one in `<preference>` tags. It does not produce a full ranking.

The judge's instructions (Appendix A) tell it to focus on whether a response "accurately and completely follows the instruction" and to ignore writing style, tone, or fluency unless they affect compliance. For prompts where tools are allowed, the instructions explicitly suggest code for checking capitalization; counting words, letters, keywords, or placeholders; checking calculation steps; and running test cases against code answers. Each code block is a separate, independent program. [S8]

**What happens inside.** The judge alternates between short text reasoning, a Python block, and the printed output of that block, which is fed back into its context. This cycle can repeat until the judge writes its verdict; during training, more than three code calls in one judgment is penalized. Error messages from failed code are shortened to their final line so they do not flood the context. [S1] [S2]

**What comes out.** A score or a preference, plus the reasoning and code that led to it. The code and its output are visible, so a person can inspect what was actually checked. [S1] [S5]

**What the training data looks like.** The authors assemble 26,361 training examples (Appendix C, Table 6): 12,450 pointwise, 12,450 pairwise, and 1,461 listwise. They come from two sources: [S2]

- **Human preference pairs** for general helpfulness (HelpSteer3), reasoning (UltraInteract, s1), coding (CodeRM), instruction following (Tulu 3), and safety (Safe-RLHF). For HelpSteer3 they keep only pairs where one answer was marked clearly better, to avoid ambiguous labels.
- **Automatically labelled pairs** built from tasks whose answers can be checked by a program. The authors sample answers from several open models (Qwen3-8B/14B, Gemma-2-9B, Gemma-3-12B) and mark each answer right or wrong using rule-checking functions (for instruction-following prompts from Tulu 3) or known solutions (for MATH, DAPO-Math, WebInstruct, and Loong). Listwise examples use 3–5 wrong answers that reach a different final answer from the right one, so the judge cannot win by spotting a trivial difference.

They also remove training prompts that share any 8-word sequence with the evaluation benchmarks. [S2]

**A first example.** Suppose a prompt asks for a poem of at least 350 words, and a response *looks* long. A text-only judge might say "about 392 words, requirement met". TIR-Judge can run a word count, see `321`, and reject the response (this is the paper's Figure 1). What the result shows: the response fails the length rule. What it does not show: whether the poem is on topic or well written; those parts still rest on the judge's ordinary text reasoning. [S1]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| LLM judge | A language model asked to evaluate responses to a prompt instead of answering the prompt itself. [S1] | Its verdict is a model prediction, not ground truth; it can be wrong. |
| Pointwise, pairwise, listwise | Score one response 1–10; pick the better of two; pick the best of more than two. [S1] | Different uses need different outputs. Pointwise scores can rank many candidates; pairwise is the most common benchmark format; listwise here names a winner only. |
| Reference answer | A known correct solution for a task. [S1] | TIR-Judge does **not** receive one when judging, unlike reference-based "verifiers". Training labels are used only to compute rewards. |
| Tool-integrated reasoning (TIR) | Reasoning that interleaves text steps with generated code and the code's execution output. [S1] | Exact operations such as counting, arithmetic, or running tests are delegated to Python instead of being guessed in text. |
| Verifiable vs. non-verifiable domain | Verifiable tasks have answers a program can check (math with a known answer, rule-based formatting); non-verifiable ones need judgment (helpfulness, safety, general chat). [S1] [S2] | The training mixture includes both so the judge learns when code helps and when plain reasoning is enough. |
| Rollout / trajectory | One complete attempt by the judge on one training example: every reasoning step, code block, execution output, and the final verdict. [S2] | RL rewards whole trajectories, so the judge is credited or penalized for its tool use, not only for its final answer. |
| Reinforcement learning (RL) with group-relative advantages | The judge samples several rollouts for the same example; each gets a reward; a rollout is reinforced if its reward is above the group average and discouraged if below. The paper uses DAPO, a variant of GRPO. [S2] | Learning depends on *differences* between attempts on the same example, which matters for how the reward weights behave (see the Worked Example). |
| Output masking | The printed Python output is part of the context but is excluded when computing the training loss. [S2] | The judge is trained on what it wrote, not to memorize strings produced by the interpreter. |
| Distillation / SFT | Supervised fine-tuning (SFT) trains a model to reproduce chosen example trajectories. In Distill, those trajectories come from a stronger teacher (Gemini-2.5-Flash with code execution). [S3] | Gives the student a head start but requires access to, and payment for, a teacher model. |
| Rejection sampling | Generate several attempts and keep only those that pass a check (here: correct verdict, valid format, error-free code). [S3] | Zero uses this to build its own SFT data from its own successful attempts, replacing the teacher. |

## Why

**Why solve this problem?** Judges are used throughout language-model development: to provide preference signals during training, to pick the best of several generated answers at inference time ("best-of-N"), and to replace costly human grading in evaluations. Many requests include precise requirements — word counts, letter counts, capitalization, arithmetic, code that must pass tests — that text-only models often get wrong when they try to check them "in their head". A judge that miscounts can reward the wrong answer, which then propagates into training or selection decisions. [S1] The paper's Table 4 shows exactly this failure: a text-only Qwen3-8B judge miscounts letters and prefers the response that breaks the rules (see Worked Example). [S5]

**What did prior work do?** Two lines of work came closest. [S1]

- **Reasoning judges trained with RL**, such as RM-R1, J1, RRM, and Think-RM, train a model to write a long chain of text reasoning before giving a verdict. This improves judging, but every check — including counting and arithmetic — still happens in natural language, and many of these models support only pairwise judging.
- **Tool-assisted judges**, such as Findeis et al. (2025) and Agentic Reward Modeling (AgentRM), give a judge access to code execution or other checkers. The paper argues these mostly **prompt** an existing model to use tools at inference time rather than **training** it to decide when and how to call tools and how to use the results; several are also built for narrow task types. Findeis et al. report gains that are consistent but task-dependent.

Separately, the RL-trained reasoning judges RM-R1 and Think-RM start RL from a distilled "cold start": they first fine-tune on trajectories from a stronger model. [S1] [S4]

**What does this paper do differently, and why?** TIR-Judge puts the Python executor **inside the RL training loop**, so the judge is rewarded for complete trajectories that include its code and the code's outputs. This directly targets the gap between "has a tool" and "knows how to use the tool for judging". Three supporting choices address the remaining gaps: [S1] [S2] [S3]

1. **A mixed training set** of tasks where code helps (math, coding, rule-following) and tasks where it does not (helpfulness, safety), with a rule that rewards *not* calling tools on helpfulness and safety prompts — so the judge learns when to abstain.
2. **All three judgment formats** in training, so one model serves pointwise, pairwise, and listwise uses.
3. **An iterative no-teacher path (Zero)** that alternates RL, rejection sampling, and SFT, so a strong judge can be trained without a frontier teacher model.

The main trade-off is that Zero costs roughly twice as much training compute as Distill (about 29 vs. 11 GPU-hours on 8 H100s for the 8B model), in exchange for removing the teacher dependency. [S6] Another trade-off is that the controlled comparison shows tool-trained judges slightly *worse* than matched text-only judges on text-centric chat and safety tasks. [S4]

## When

**Who would use it, and for what.** A team building a reward model or an automatic evaluator — for example, to pick the best of 16 sampled math solutions, to choose between two code completions, or to grade instruction-following outputs — could use a TIR-Judge-style judge when the prompts contain constraints that can be checked exactly by code. The paper tests this in two ways: [S4] [S7]

- **Judging benchmarks.** Seven public benchmarks: PPE Correctness (with subsets from MMLU-Pro, MATH, GPQA, MBPP-Plus, and IFEval), IFBench, CodeJudgeBench, RewardBench, RM-Bench, and JudgeBench for pointwise and pairwise judging, and RewardBench 2 for listwise judging. Each benchmark has a reference label for which response is better; the score is the percentage of cases where the judge agrees. TIR-Judge is compared with off-the-shelf judges (GPT-4o, o1-mini, DeepSeek-R1, Claude, Gemini-2.5-Flash, Qwen3), scalar reward models, the RL-trained text reasoning judges above, and tool-using baselines (Gemini-2.5-Flash with code, AgentRM, and Qwen3 with the same Python tool but no TIR-Judge training).
- **Best-of-N selection.** Policy models generate 16 answers per problem on AIME 2024/2025, BigCodeBench, and IFEval; the judge picks one, and the score is how many problems the picked answer solves. Pairwise and listwise judges run a knockout tournament to pick a winner.

**What the results show.** [S4] [S7]

- On PPE Correctness in the **pairwise** setting (Table 1), TIR-Judge-Zero 8B averages **75.7%** versus **65.7%** for Qwen3-8B given the same tool without training, and **65.5%** for untrained Qwen3-8B without tools. That 75.7% is roughly level with the much larger text reasoning judges RRM-32B (75.3%) and RM-R1-Distill-32B (75.6%).
- On RewardBench 2 (**listwise**, Table 2), TIR-Judge-Zero 8B averages **73.4%** versus **76.5%** for Claude-Opus-4, i.e., about 96% of it.
- In best-of-N on AIME 2024 with Qwen-2.5-32B as the answer generator (Appendix E, Table 7), a single sample solves 3 of 30 problems, majority voting over 16 solves 4, the pairwise TIR-Judge-Zero 8B picks answers solving 13, and the RRM-7B baseline picks answers solving 8.
- Zero matches Distill rather than dominating it: Zero is better on 4 of 6 benchmarks in pointwise and 3 of 6 in pairwise. [S4]

These numbers measure agreement with each benchmark's reference labels, not correctness on arbitrary real-world prompts.

**What still needs a separate check.** Before relying on such a judge:

- Validate it against human or verified labels from **your** domain. The paper's gains are largest on reasoning and instruction-following; on RM-Bench chat and safety the matched text-only judge was slightly better (Figure 4(a)). [S4]
- Inspect the generated code. Successful execution shows that the program ran, not that it checked the right property; in the Worked Example below, for instance, the judge's check is case-sensitive, which is a choice about what "the letter o" means. [S5]
- Run the generated code in an isolated sandbox. *(Implication, not tested in the paper:* the judge executes model-written code, so isolation is a deployment requirement.)*
- Check position bias if order matters to you. *(Implication:* pairwise results are reported on a single random ordering of the two responses (Appendix D), so the paper does not measure whether swapping A and B changes the verdict.)* [S4]
- Use a different evaluator for stylistic preferences. The judge's prompt tells it to ignore style, tone, and fluency unless they affect compliance. [S8]

The authors list only Python execution as a tool and name expanding the tools and training tasks as future work, so other tools, such as web search, are untested here. [S4]

## How

![Original summary diagram of TIR-Judge: panel A shows a judgment loop from prompt and responses through text reasoning, Python code, and sandbox output back to reasoning, ending in a score or preference; panel B shows the reward formula and its four possible values; panel C shows the Distill path (teacher trajectories, SFT, RL) and the Zero loop (RL, rejection sampling, SFT from the initial model, RL, repeated).](arxiv-2510.23038.png)

*Original summary, not a figure from the paper, based on [§3 equation 1, §4.2 equation 3, §4.3, and Figure 2](https://arxiv.org/pdf/2510.23038v2#page=4). Notice in panel B that, as written, a valid but wrong verdict earns 0.9; in panel C, each Zero round fine-tunes from the **initial** model rather than the previous checkpoint. [S1] [S2] [S3]*

1. **Build labelled judging examples.** Collect human preference pairs and generate checkable pairs as described in **What**, then format each example as a pointwise, pairwise, or listwise task (26,361 examples in total). The label says which response should win; the judge never sees it, but the trainer uses it to compute rewards. [S2]
2. **Let the judge attempt each example several times with Python available.** For one training example, the current judge produces a group of rollouts (8 per example in the main RL setting). In each rollout it reasons, may write a ```` ```python ```` block, receives the ```` ```output ```` block from a sandbox, and continues until it writes a verdict. Error messages are cut to their last line. [S2] [S4]
3. **Score each rollout.** The paper defines three checks: [S2]
   - **Correct (R<sub>c</sub>):** the verdict matches the label. For pointwise training, the judge scores the preferred and rejected responses separately, and the verdict counts as correct if the preferred one gets the higher score.
   - **Format valid (R<sub>f</sub>):** scores and preferences use the required tags, code uses the required fences, and — for safety and general-helpfulness prompts only — the judge used no tools.
   - **Tool use valid (R<sub>t</sub>):** every code block ran without error and there were at most three calls.

   These combine as equation 3: **R = 0.1 × R<sub>c</sub> + 0.9 × [R<sub>f</sub> = 1 and R<sub>t</sub> = 1]**. As written, a valid but wrong verdict therefore earns 0.9, and full reward (1.0) requires all three checks to pass. The Worked Example shows what this means once rewards are compared within a group.
4. **Update the judge.** DAPO compares each rollout's reward with the group's mean and standard deviation, increases the probability of above-average rollouts, and decreases below-average ones. Examples on which every rollout was right, or every rollout was wrong, are dropped because they give no contrast. Python output tokens are masked from the loss. Main RL settings: clip range 0.2/0.3, KL weight 0.01, maximum response 8,192 tokens, learning rate 1e-6, 2 epochs; 5% of each task's prompts are held out for validation. [S2] [S4]
5. **Choose how to start.** [S3] [S6]
   - **Distill:** Gemini-2.5-Flash with code execution judges the training examples; only trajectories with a correct verdict are kept (about 10,000). The student is fine-tuned on them, then trained with RL as above.
   - **Zero:** Start RL directly from the untrained backbone. Then, for each prompt, sample 4 trajectories from the RL-trained judge, keep only those with full reward (correct, well-formatted, error-free), and of those keep the shortest or the one with the fewest tool calls. Fine-tune the **original backbone** on this self-generated set, run RL again, and keep the checkpoint with the best held-out validation accuracy. Repeat. The paper reports two such repeats after the first RL round (Figure 5), with the largest gain after the first.
6. **Judge new cases.** At use time, supply the prompt and candidates only. The judge may or may not call Python, then outputs a tagged score or preference. In best-of-N selection, a pointwise judge scores every candidate and the highest is chosen; pairwise and listwise judges run a knockout tournament. [S1] [S7]

## Worked Example

**Paper example:** Table 4, from the IFEval subset of PPE. The paper's code comment notes that the count is case-sensitive; comments are omitted below. [S5]

- **Prompt:** "Write a letter to your friend who recently moved away. Your response should be in English, and in all capital letters. The letter o should appear at least 40 times."
- **Response A:** a letter written entirely in capitals ("MY DEAREST FRIEND, IT HAS BEEN SO LONG SINCE YOU MOVED AWAY…").
- **Response B:** a similar letter that drifts into garbled text with some lowercase words ("…FRIEND.remember M UPDATE … THEREOOVER … Oast THOUGHTS…").
- **Correct verdict (benchmark label):** A, because B breaks the all-capitals rule.

**What TIR-Judge-Zero 8B does.** It writes a plan in text ("ensure both responses are in all capital letters; count the number of times the letter 'O' appears"), then runs:

```python
count_o_a = response_a.count('O')
count_o_b = response_b.count('O')
is_upper_a = response_a == response_a.upper()
is_upper_b = response_b == response_b.upper()
```

The sandbox prints `Response A - 'O' count: 58, All caps: True` and `Response B - 'O' count: 60, All caps: False`. The judge outputs `<preference>A</preference>`, which is correct.

Notice what decided the case: **both** letters pass the "at least 40 O's" rule (58 and 60), so the letter count alone would not separate them. The capitalization check is what makes B fail. The comparison `response == response.upper()` is exact for the whole string: one lowercase letter anywhere makes it `False`.

**What text-only Qwen3-8B does on the same pair.** It counts by hand, phrase by phrase, and concludes that A has 23 O's and B has 20, so *both* fail the 40-O rule. It also marks B as all-capitals, which is wrong. It then says B "contains more 'O' letters (20) compared to Response A (23)" — contradicting its own numbers — and prefers B. Every step that needed exact counting or character inspection went wrong. [S5]

**What this example does and does not show.** It shows a concrete failure mode of text-only judges (miscounting and misreading characters) that a code check removes. It does not show that TIR-Judge always writes the right check: here the judge chose a case-sensitive count of `'O'`, which happened not to matter because A was all capitals anyway. Nor does it say anything about the parts of a prompt code cannot check, such as whether the letter sounds friendly. [S5]

**Derived example:** how the reward behaves within a group. This example is derived from equation 3 and the group-normalized advantage in §4.2, using illustrative toy rollouts. The paper uses 8 rollouts per example; 4 are used here for brevity, and the standard deviation is taken over the group (the paper does not state whether it uses the population or sample formula, which changes only the scale). [S2]

Take one pairwise training example whose label is A. Four rollouts produce:

| Rollout | Verdict | Format and tools | Reward R | Advantage (R − mean) / std |
| --- | --- | --- | --- | --- |
| 1 | A (correct) | valid | 0.1 + 0.9 = **1.0** | (1.0 − 0.5) / 0.453 = **+1.10** |
| 2 | B (wrong) | valid | 0 + 0.9 = **0.9** | (0.9 − 0.5) / 0.453 = **+0.88** |
| 3 | A (correct) | 4 code calls (over the limit) | 0.1 + 0 = **0.1** | (0.1 − 0.5) / 0.453 = **−0.88** |
| 4 | B (wrong) | code raised a syntax error | 0 + 0 = **0.0** | (0.0 − 0.5) / 0.453 = **−1.10** |

Mean reward = 0.5; group standard deviation ≈ 0.453. Two of four are correct, so the example is kept (not all-right or all-wrong). The **wrong but valid** rollout 2 is pushed *up* strongly, while the **correct but invalid** rollout 3 is pushed *down*: when validity differs within a group, validity dominates the learning signal.

Now suppose all four rollouts are valid, two correct and two wrong: rewards 1.0, 1.0, 0.9, 0.9. Mean = 0.95, standard deviation = 0.05, and the advantages become +1, +1, −1, −1. Dividing by the small standard deviation restores a full-strength correctness signal, so the 0.1 weight does not by itself make correctness unimportant once the judge reliably produces valid output.

What this shows: the 0.1/0.9 split, as written, first teaches format and clean tool use and then, among valid attempts, teaches correctness. What it does not show: whether the authors intended this weighting (the paper does not explain the choice) or how often mixed-validity groups occurred in their training; the paper reports neither. [S2]

## Differentiators

- **Trained tool use versus a tool added at test time.** The paper's most direct comparison is Qwen3 with the identical Python tool but no TIR-Judge training: on PPE pairwise, Qwen3-8B-Tool scores 65.7% versus 65.5% for Qwen3-8B without tools, a negligible change, and in pointwise PPE the tool version drops from 61.1% to 56.7%. The trained TIR-Judge-Zero 8B reaches 75.7% (pairwise) and 70.3% (pointwise). Gemini-2.5-Flash with tools also sometimes scores below Gemini without tools; the authors attribute this to a turn limit on tool calls, with the model sometimes calling tools excessively or not terminating. [S4]
- **Tools versus text, with training held fixed.** In a controlled ablation, the authors disable code execution during RL while keeping the training data the same. Tool-trained judges score higher on reasoning and instruction-following subsets and slightly lower on RM-Bench Chat and Safety (Figure 4(a)). Code is therefore not a universal improvement; it helps where checks are computable. [S4]
- **Training mixture matters.** Training Zero on only one category (only instruction following, only coding, only reasoning, or only helpfulness and safety) transfers poorly across subtasks; the mixed set generalizes best (Figure 3). The authors attribute this partly to too few tool-use prompts in single-category training. [S4]
- **Zero is teacher-free, not label-free or SFT-free.** Zero copies no teacher trajectories, but it still uses the human and automatically checked labels to compute rewards and to decide which of its own trajectories to keep, and it uses SFT between RL rounds. Rejection sampling with SFT alone (no RL) gives only modest gains in Figure 5, which the authors read as evidence that online RL is necessary. [S2] [S3] [S4]
- **Zero versus Distill: cost and recommendation.** For 8B, the authors estimate Zero at 29.0 GPU-hours (2.5 SFT, 3.5 rejection sampling, 23.0 RL) and about $690, versus Distill at 11.0 hours and about $340 including roughly $130 of teacher API fees (Table 8). They recommend Distill when a stronger teacher exists and can be used, and Zero when no better teacher exists or teacher APIs are ruled out, for example by privacy constraints. These costs depend on their pricing assumptions. [S6]
- **Better code, not just better formatting.** Among 8B judges, syntax errors in generated code fall from 4.95% (Qwen3-Tool) to 3.65% (Distill) and 1.20% (Zero); format errors were already under 1% for the untrained backbone (Table 3). The authors use this to argue that the gains come from better code and reasoning, not from learning the output format. [S5]
- **Inference cost.** Figure 6 plots PPE accuracy against prompts per second and the authors report that TIR-Judge is faster than the text reasoning baselines compared, which they attribute to keeping the shortest trajectories with the fewest tool calls during rejection sampling. This is the authors' measurement on their setup; tool latency in other sandboxes may differ. [S4]
- **Reward details that shape behavior.** The no-tool requirement for safety and helpfulness prompts is applied by training data category; the paper does not report how often the trained judge actually calls tools on such prompts at test time. The three-call limit and the error-free requirement are training signals, not guarantees that the generated check is the right one. [S2]

## Relationships

Related to [Understanding Tool-Integrated Reasoning](arxiv-2508.19201.md): TIR-Judge cites that paper (Lin and Xu, 2025) as theoretical analysis of why tool-integrated reasoning helps. That paper studies Python-assisted math solving and a training signal for early tool calls; TIR-Judge applies tool-integrated RL to evaluating other models' responses. [S1]

## Source Locators

- S1: §1–3 (motivation, prior work, and judgment setup), pp. 1–4; Figure 1; footnote 1, p. 3
- S2: §4.1–4.2 (training data, tool-integrated RL, and rewards), pp. 4–6; equations 2–3; Appendix C, Table 6, p. 22
- S3: §4.3 (Distill and Zero training), pp. 6–7; Figure 2
- S4: §5.1–5.3 (setup, main results, and ablations), pp. 7–10; Tables 1–2; Figures 3–6; Appendix B, Table 5, pp. 20–21; Appendix D, pp. 22–23; §6 (conclusion), p. 12
- S5: §5.5 (code-error analysis and IFEval case study), pp. 10–11; Tables 3–4
- S6: Appendix F (training-cost estimates and recommendations), pp. 23–24; Table 8
- S7: §5.4 (best-of-N evaluation), p. 10; Figure 4(b); Appendix E, p. 23; Table 7
- S8: Appendix A (judge prompt templates with and without tools), pp. 18–20; Figures 7–12

## FAQ
