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
  S1: "§1–3 (motivation, prior work, and judgment setup), pp. 1–4; Figure 1"
  S2: "§4.1–4.2 (training data, tool-integrated RL, and rewards), pp. 4–6; Appendix C, Table 6, p. 22"
  S3: "§4.3 (Distill and Zero training), pp. 6–7; Figure 2"
  S4: "§5.1–5.3 (benchmark setup, results, and ablations), pp. 7–10; Tables 1–2 and Figures 3–6; Appendix D, p. 22"
  S5: "§5.5 (code-error analysis and case study), pp. 10–11; Tables 3–4; Appendix B, p. 20"
  S6: "Appendix F (training-cost estimates), pp. 23–24; Table 8"
  S7: "§5.4 (best-of-N evaluation), p. 10; Appendix E, pp. 23–24"
relationships: []
---

# Incentivizing Agentic Reasoning in LLM Judges via Tool-Integrated Reinforcement Learning

## Overview

TIR-Judge trains a language model to **judge other model responses**, using Python when a check needs computation. Given a prompt and candidate answers, the judge can write and execute code, read the result, and then score or select an answer. This is a trained evaluation model, not an ordinary answer generator or a guarantee that every judgment is correct. [S1] [S2]

## What

The framework trains judges on approximately 26,000 examples spanning instruction following, math, coding, helpfulness, and safety. The training signal combines human preferences with labels obtained by checking answers against rules or known solutions. At evaluation time the judge sees the original prompt and candidate responses, **not the reference answer**; depending on the format, it assigns a score, chooses between two answers, or picks the best of several. [S1] [S2]

For example, if a response must contain at least three capital `O` characters, the judge can count them with Python instead of guessing. The result checks that requirement only: choosing a good response can still depend on meaning, other instructions, and whether the judge wrote the right check. [S1] [S5]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| LLM judge | A language model asked to evaluate responses to a prompt. [S1] | Its assessment is itself a model prediction, not ground truth. |
| Pointwise, pairwise, listwise | Score one response; choose between two; or choose the best from more than two. [S1] | Different applications need different outputs; the paper's listwise task selects a winner, not a full ranking. |
| Tool-integrated reasoning | The judge interleaves its reasoning with generated Python code and receives execution results before its verdict. [S1] | Code can check counts or calculations that text-only reasoning might get wrong. |
| Reinforcement learning (RL) | Training that samples judge attempts and updates the model using rewards for their outcomes. [S2] | The model learns from entire judgment attempts, including tool use, not only from an example answer. |
| Distillation and supervised fine-tuning (SFT) | Distillation here copies accepted trajectories from a stronger teacher; SFT trains on selected examples. [S3] | Zero avoids teacher-generated trajectories but still uses SFT and labeled data. |

## Why

**Why solve this problem?** Human evaluation is costly, but text-only judges can miscount or make arithmetic errors while assessing answers with precise requirements. An incorrect judgment can then select a worse answer or give misleading feedback. [S1]

**What did prior work do?** Reasoning judges such as RM-R1 train models to reason in text before deciding; tool-assisted judge work such as Findeis et al. studies providing tools at evaluation time. The authors argue that these approaches respectively leave precise checks to text reasoning or do not generally train the judge's reasoning and tool use together. [S1]

**What does this paper do differently, and why?** TIR-Judge trains the judge with a Python executor inside the evaluation loop and examples where using code is and is not useful. RL rewards judgment accuracy, format, and valid tool use, so a model can learn to incorporate execution results rather than merely receiving a tool at test time. The trade-off is that generated checks can still be wrong or incomplete, and executing generated code requires a suitably isolated environment. The latter is a practical implication of executing model-generated programs, not a failure measured by the paper. [S1] [S2]

## When

An evaluation team comparing two generated answers can try TIR-Judge when requirements include countable or calculable constraints. Compare its choices with held-out human or verified labels, inspect the generated code, and test separately on the intended domain: a successfully executed program does not prove that the program checked the right property, nor that the remaining subjective assessment is reliable. [S1] [S5]

The authors compare Qwen-based 4B and 8B TIR-Judge variants with text-only reasoning judges and tool-enabled baselines on seven benchmarks. On PPE Correctness in the **pairwise** setting, TIR-Judge-Zero 8B scores **75.7%** versus **65.7%** for Qwen3-8B-Tool; on RewardBench the same rows score **89.1%** versus **86.2%**. These benchmark-specific results compare predicted preferences with reference labels, not real-world correctness everywhere. The controlled ablation reports tool-trained judges stronger on reasoning and instruction-following tasks, but slightly weaker on RMBench's chat and safety tasks than the corresponding text-only models. [S4]

## How

![Original summary of Zero training and a judge evaluating responses with optional Python execution.](arxiv-2510.23038.png)

*Original summary of [Figure 2 and §§3–4](https://arxiv.org/pdf/2510.23038v2#page=4): Zero uses labeled tasks to improve its own trajectories; a trained judge can then use Python while assessing new responses. The diagram does not show the alternative teacher-distilled training path. [S1] [S2] [S3]*

1. **Prepare labeled judgments.** Collect human preference pairs and generate additional pairs for tasks whose answers can be checked against rules or known solutions. Convert examples into pointwise, pairwise, and listwise tasks; the paper reports 26,361 total examples across these formats. [S2]
2. **Train on tool-using attempts.** Sample multiple judge trajectories, let the judge call a Python interpreter, and score each trajectory against the training preference. The RL objective compares rewards within each group of attempts; execution output is fed back to the judge but masked from the training loss. The paper limits a trajectory to three tool calls and discourages tool use for safety and general-helpfulness prompts. [S2]
3. **Choose a training path.** Distill first uses about 10,000 accepted trajectories from a stronger Gemini teacher for SFT, then applies RL. Zero starts with RL from the initial model, samples its own attempts, keeps valid correct ones, uses those for SFT, and runs another RL round. Repeating this process does not remove the need for the reference labels used to select attempts. [S3]
4. **Judge new responses.** Supply the instruction and candidates without the reference answer. The judge may execute code, inspect the result, and output a score or preference. A user of the judgment should still check the generated verification and overall decision. [S1]

## Worked Example

**Illustrative example:** A prompt asks for an all-capital response containing at least three `O` characters. Candidate A is `GO GO GO`; candidate B is `Go GO GO`. The following toy check models the sort of code a judge could write; it is not an output reported by the paper. [S1] [S5]

```python
for name, response in [("A", "GO GO GO"), ("B", "Go GO GO")]:
    print(name, response.count("O"), response == response.upper())
```

The results are `A 3 True` and `B 2 False`. A meets both stated constraints; B fails both, so a judge comparing only these constraints would prefer A. The code counts uppercase `O` exactly, and the uppercase check tests the whole string. The example does not establish how the judge would resolve additional requirements, such as a meaningful topic, or prove that it would always generate this code. [S1] [S5]

## Differentiators

- **Training rather than just adding a tool:** The paper reports that simply adding code execution to its Qwen baselines produced little benefit or negative results on some tasks; the trained variants generally improved. This does not imply code always helps: the matched text-only ablation was slightly better on chat and safety. [S4]
- **Zero is not label-free or SFT-free:** It avoids teacher-distilled judge trajectories, but uses human and automatically verified preference labels, rejection sampling, and SFT between RL rounds. In Table 1, Zero and Distill trade wins across benchmarks rather than one universally dominating. [S2] [S3] [S4]
- **Reward and tool limits matter:** As written, the paper's reward is `0.1 × correctness + 0.9 × valid_format_and_tool_use`; a wrong verdict with valid format and tool use therefore receives 0.9, while full reward requires all checks. The paper limits calls to three; a tool-free valid judgment can still be appropriate. These are training signals, not proof of correct reasoning. [S2]
- **Compute is a trade-off:** For 8B training, the authors estimate 29 hours on eight H100 GPUs for Zero versus 11 hours for Distill; their estimated totals are about $690 and $340 respectively, with Distill including a teacher API charge. Costs depend on their pricing assumptions and exclude any claim of universal deployment cost. [S6]

## Relationships

No typed relationships to existing wiki entries have been established. [S1]

## Source Locators

- S1: §1–3 (motivation, prior work, and judgment setup), pp. 1–4; Figure 1
- S2: §4.1–4.2 (training data, tool-integrated RL, and rewards), pp. 4–6; Appendix C, Table 6, p. 22
- S3: §4.3 (Distill and Zero training), pp. 6–7; Figure 2
- S4: §5.1–5.3 (benchmark setup, results, and ablations), pp. 7–10; Tables 1–2 and Figures 3–6; Appendix D, p. 22
- S5: §5.5 (code-error analysis and case study), pp. 10–11; Tables 3–4; Appendix B, p. 20
- S6: Appendix F (training-cost estimates), pp. 23–24; Table 8
- S7: §5.4 (best-of-N evaluation), p. 10; Appendix E, pp. 23–24

## FAQ
