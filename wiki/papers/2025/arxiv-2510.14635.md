---
schema_version: 4
id: arxiv-2510.14635
title: "ATGen: Adversarial Reinforcement Learning for Test Case Generation"
year: 2025
authors: [Qingyao Li, Xinyi Dai, Weiwen Liu, Xiangyang Li, Yasheng Wang, Ruiming Tang, Yong Yu, Weinan Zhang]
topics: []
source:
  version: v1
  url: https://arxiv.org/pdf/2510.14635v1
sources:
  S1: "§§1–3, pp. 1–3 (motivation, prior work, and task)"
  S2: "§4.1 and Figure 1, pp. 3–4 (test-generator training and rewards)"
  S3: "§4.2, pp. 4–5 (adversarial code sampling and modes)"
  S4: "§§5.1–5.2 and Table 1, pp. 5–7 (data, metrics, and main results)"
  S5: "§5.3 and Tables 2–3, pp. 6–8 (accuracy–attack trade-off)"
  S6: "§5.4 and Figures 2–3, pp. 8–9 (downstream applications)"
  S7: "§5.5 and Table 4, p. 9; Appendix A.2 and Table 5, pp. 13–14 (sampling analyses)"
  S8: "Appendix B and Tables 6–8, pp. 14–15 (prompts and sum example)"
  S9: "SWE-bench v3, §§2.1–2.2, pp. 2–3 (https://arxiv.org/pdf/2310.06770v3#page=2)"
relationships:
  - paper: arxiv-2310.06770
    type: related_to
    reason: ATGen trains a test generator for faulty programming-contest solutions; SWE-bench uses existing tests to evaluate patches for repository issues.
---

# ATGen: Adversarial Reinforcement Learning for Test Case Generation

## Overview

ATGen trains a language model to write tests that expose bugs in generated code. Given a programming problem and a possibly faulty program, the trained model proposes an input and the output that the problem says should result. During training, another model supplies candidate programs that evade the current test while failing a trusted test suite. The test generator learns from these changing challenges using reinforcement learning, a process that adjusts a model using rewards for its outputs. [S1] [S2] [S3]

ATGen is a **test generator**, not a program repair system or an independent proof that code is correct. Its training and evaluation use reference solutions and tests; once trained, its proposed expected outputs can still be wrong. [S1] [S2] [S4]

## What

The input is a problem description and one candidate implementation. The output is a test case: an input to run and the expected output. A useful test must both give the correct expected output and make the candidate program produce a different result or fail. For example, for addition, a test claiming `2 + 3 = 6` could make a correct program appear faulty; the expected answer needs checking as much as the code does. [S1]

During training, ATGen checks the proposed expected output by running a reference solution, and checks whether the candidate fails that test. It also uses a human-written reference test suite to identify adversarial candidate programs. At application time the generator can propose a test from the description and candidate alone, but without a trusted oracle—a way to establish the correct answer—the user cannot assume the proposed expected output is right. [S1] [S2] [S3] [S8]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Test case | An input and its expected output for a programming problem. | An input that exposes a bug is not a usable test if its expected output is wrong. [S1] |
| Reference solution (`C_gold`) | A trusted implementation run on a generated input to check its expected output. | It supplies the output-accuracy signal during training and evaluation; its correctness is an assumption. [S1] [S2] |
| IO accuracy | The percentage of generated tests whose expected output matches the reference solution's output on that input. | It measures whether the model supplies the right answer, not whether the input finds a bug. [S4] |
| Attack success / attack rate | A test succeeds when its expected output is correct and the candidate program fails or returns a different output; attack rate reports the percentage of tests meeting both conditions. | A mismatch alone is not enough: an incorrect test can falsely accuse correct code. [S1] [S2] [S4] |
| Adversarial code (`C_adver`) | A sampled program that passes the current generated test but fails at least one reference-suite test. | It evades that particular test, so it gives the generator another bug to learn to find. [S3] |
| Input attack rate | The rate at which generated inputs expose the buggy program when paired with outputs from the reference solution instead of the model's predicted outputs. | It separates finding a revealing input from predicting its correct output. [S5] |
| GRPO | The reinforcement-learning algorithm used to update the test generator from rewards; the paper describes it as not requiring a separate critic model. | GRPO trains the generator to favor useful tests rather than only imitate a fixed collection of examples. [S2] |

## Why

**Why solve this problem?** Language-model-written code can look plausible while failing on a particular input. Finding a revealing input is not sufficient if the test's expected result is itself incorrect, and manually writing tests for every generated solution is expensive. [S1]

**What did prior work do?** Prompting methods ask a general model to generate tests; UTGen specializes a model using supervised fine-tuning on a fixed dataset of code and tests. The authors argue that a fixed collection of buggy programs limits the range of bugs seen during training, while predicting correct outputs remains difficult. This is the paper's motivation, not a proof that every static method fails on new bugs. [S1]

**What does this paper do differently, and why?** ATGen rewards correct, bug-revealing tests and refreshes the buggy training programs with sampled candidates that pass the current test but fail a reference suite. Those replacements target a weakness of the current test rather than repeating only the initial examples. The trade-off is that sampling and checking candidates costs extra execution, and both reward and selection depend on reference artifacts. [S2] [S3] [S7]

## When

A team comparing several generated solutions to a programming challenge could use ATGen to propose tests, run the candidates, and prefer a solution that passes more of those tests. The paper also uses generated tests as a reward when training a separate code generator. In both applications, the tests are a signal for ranking or training, not a guarantee of correctness. [S6]

The reported test-generation evaluation uses a subset of 3,000 APPS and Codeforces problems with buggy programs sampled from GPT-4o-mini. The authors report 16,822 training and 911 test `(problem, buggy program)` pairs, and use reference solutions and human-written suites to judge them. These results do not establish effectiveness on real repository patches or other domains. **Implication:** a wrong reference, an out-of-spec input, or an incorrect generated expected output can undermine the judgment; validate tests independently when possible. Running generated code also calls for isolation and resource limits. [S3] [S4]

## How

1. **Start with a problem and a buggy program.** The test generator receives the description `Q` and candidate code and proposes a test `T_gen = (input, expected output)`. Its prompt asks for both a correct input-output pair and a failure of the candidate. [S1] [S8]
2. **Reward the test generator.** A reference solution checks the proposed output. The attack reward is available only if that output is correct and the buggy program fails the test. A separate format reward checks the requested response structure. The main setup weights output accuracy, attack, and format equally, and GRPO uses the rewards to update the test generator. [S2] [S4]
3. **Find a new challenge.** A separate code generator samples solutions from the problem description. ATGen keeps a sampled program as adversarial only if it **passes the current generated test** and **fails at least one test in the reference suite**. Passing the generated test makes that particular test ineffective against the new program; it does not prove that the new bug is globally harder or that all other generated tests would miss it. [S3]
4. **Choose when to replace the bug.** In unconditional mode, ATGen tries this sampling for every training instance. In adaptive mode, it tries to find a replacement only after the current test already catches the original bug; otherwise it keeps the original. The selected adversarial program becomes a new training challenge. The code generator is sampled and filtered in this process; the paper does not describe updating it with the test generator's RL reward. [S3]
5. **Use the trained generator.** Given a new description and candidate program, the model proposes an input and expected output. A user can run the test or compare candidates, but should not mistake a generated expected output for an independently verified answer. [S1] [S6] [S8]

![ATGen's test generator receives a problem and buggy code, receives rewards for its test, and trains on sampled code that passes that test but fails a reference suite.](arxiv-2510.14635.png)

*Paper [Figure 1, p. 4](https://arxiv.org/pdf/2510.14635v1#page=4), cropped; Li et al., 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The top panel trains the test generator; the bottom selects a new program that the current generated test misses. Original caption: “The overall architecture of the ATGen framework. The top panel shows the core RL training loop: the test generator (policy) receives a state (Q, C_adver) and generates a test case T_gen (action). It then receives a multi-component reward. The bottom panel shows the adversarial data generation loop: a code generator is tasked to sample a new, harder adversarial code C_adver that passes the current T_gen but fails against a ground-truth test suite T_gold. This new C_adver is then fed back into the training loop, creating a dynamic curriculum.” [S2] [S3]*

## Worked Example

**Derived example:** The paper's prompt appendix uses an addition program with a hidden error for inputs at or above 5. The values and replacement program below are constructed to show the full ATGen loop; they are not reported experimental results. Suppose the task is to add two nonnegative integers, and the trusted reference returns `a + b`. [S3] [S8]

1. **Catch the first bug.** The initial program returns `a + b` when `a < 5`, and `0` otherwise. The generator proposes input `(5, 2)` with expected output `7`. The reference returns `7`, but the initial program returns `0`, so the test is both correct and successful at exposing this bug. An adaptive-mode run can now try to find a replacement.
2. **Select an adversarial program.** Suppose sampling produces a program that returns `a + b` when `b > 0`, and `0` otherwise. It returns `7` for `(5, 2)`, so the current generated test passes. But a reference-suite test `(3, 0) → 3` fails: the sampled program returns `0`. It therefore meets both selection conditions and can replace the first buggy program for training.
3. **Challenge the test generator again.** For the new program, a test `(3, 0) → 3` has the reference output and exposes the new bug. A proposal `(3, 0) → 2` would be incorrect even though the buggy program returns a different value, so it must not receive the successful-attack reward. The example illustrates the feedback; it does not imply the trained model will always discover `(3, 0)` or verify every program. [S1] [S2] [S3]

## Differentiators

- **Measured gains and the adversarial contribution.** On the authors' held-out pairs, Table 1 reports the following results for 7B models. Attack rate counts tests whose expected output is correct and which make the buggy program fail. The non-adversarial row already improves over UTGen; adaptive sampling adds 2.97 percentage points of attack rate in this comparison. [S4]

  | Method | IO accuracy | Attack rate |
  | --- | --- | --- |
  | Prompted Qwen2.5-7B-Instruct | 26.56% | 14.37% |
  | UTGen (7B) | 31.83% | 16.24% |
  | ATGen without adversarial sampling | 71.56% | 34.02% |
  | ATGen, adaptive sampling | 74.42% | 36.99% |

- **Revealing inputs versus correct tests.** In a non-adversarial reward ablation, explicitly rewarding raw input attack raised input attack rate to 62.56%, but IO accuracy was 44.67%; the final valid attack rate was 30.07%. Finding a difficult input and predicting its answer are different capabilities. [S5]
- **Sampling is not free or uniformly better.** In one 7B analysis, increasing the sampling retry limit from 10 to 30 raised the adversarial-code ratio from 17.1% to 23.7% and input attack rate from 47.96% to 49.94%, while IO accuracy fell from 74.09% to 70.69%. The paper does not specify what happens if no qualifying adversarial program is found within the retry limit. [S3] [S7]
- **Downstream evidence is task-specific.** In the paper's APPS Best-of-N experiment, multiple candidate programs are tested and the highest-scoring candidate is selected. With 10 generated tests per candidate, ATGen's selected solutions achieved 35.00% pass@1 on private reference tests versus 30.67% using UTGen's tests. The paper does not state the number of candidates `N` in that description. It also reports better APPS and Codeforces results for a code generator trained with ATGen-derived rewards. These are separate evaluations from the test attack rate. [S6]
- **Reported adaptive numbers vary by table.** Table 1 gives 74.42% IO accuracy and 36.99% attack rate for adaptive 7B ATGen, whereas Table 5 gives 74.09% and 36.22% for its adaptive sampling comparison. The paper does not explain the difference, so the numbers should be compared within their own reported settings. [S4] [S7]

## Relationships

- **Related to** [SWE-bench](../2024/arxiv-2310.06770.md): both use execution tests to assess code, but ATGen trains a generator to find bugs in programming-contest solutions, whereas SWE-bench evaluates patches for real repository issues using task tests. ATGen does not report a SWE-bench evaluation. [S1] [S4] [S9]

## Source Locators

- S1: §§1–3, pp. 1–3 (motivation, prior work, and task)
- S2: §4.1 and Figure 1, pp. 3–4 (test-generator training and rewards)
- S3: §4.2, pp. 4–5 (adversarial code sampling and modes)
- S4: §§5.1–5.2 and Table 1, pp. 5–7 (data, metrics, and main results)
- S5: §5.3 and Tables 2–3, pp. 6–8 (accuracy–attack trade-off)
- S6: §5.4 and Figures 2–3, pp. 8–9 (downstream applications)
- S7: §5.5 and Table 4, p. 9; Appendix A.2 and Table 5, pp. 13–14 (sampling analyses)
- S8: Appendix B and Tables 6–8, pp. 14–15 (prompts and sum example)
- S9: SWE-bench v3, §§2.1–2.2, pp. 2–3 (https://arxiv.org/pdf/2310.06770v3#page=2)

## FAQ
