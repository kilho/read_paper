---
schema_version: 1
kind: algorithm
paper: arxiv-2505.02387
title: "RM-R1: Reward Modeling as Reasoning"
year: 2026
source:
  version: v4
  url: https://arxiv.org/pdf/2505.02387v4
sources:
  S1: "§1–2.1, pp. 1–4; Figure 2 and Eqs. 1–3 (model types, pairwise inputs, and generated judgment)"
  S2: "§2.2, p. 4, Eqs. 4–6; Appendix D, p. 17 (teacher traces and distillation objective)"
  S3: "§2.3–2.3.2, pp. 4–5, Figure 3 and Eqs. 7–8; Appendix E, p. 17, Eqs. 9–10 (prompt, reward, and update)"
  S4: "§3.1, p. 5; Appendix F.2 and Table 5, p. 18 (preference sources and cleaning)"
  S5: "§1, p. 2; Appendix C and Figure 6, p. 16; Appendix G, p. 19 (model variants and training scale)"
---

# RM-R1: Reward Modeling as Reasoning

## Core Idea

A conventional scalar reward model: [S1]

- Learns to assign a numeric score to a response to a request.
- At use time, scores the candidates and compares the scores, without generating a written review.

The instruction-model route to RM-R1: [S1] [S2] [S3]

- First learns to write a review from teacher examples, then practices writing its own reviews and gets feedback on which candidate it picks.
- At use time, writes request-specific grading criteria or works out a solution before judging both candidates and picking one.

**Important distinction.** RM-R1 trains the **judge**, not the models that wrote the candidate answers. The reward used to train the judge is not the judge’s output: the judge outputs a written comparison and an A/B verdict, while the trainer computes a numeric reward by checking that verdict against a stored label. [S1] [S3]

## Input Contract

**Illustrative example:** A shopper asks a question about a discount. This pair and its label are made up for the walkthrough, not drawn from the paper’s datasets. [S1]

| Field | Toy value | Who sees it? |
| --- | --- | --- |
| Request | An item costs $80. Apply 15% off the item, then add $5 shipping. What is the total? | The judge and trainer |
| Response A | $73: subtract $12 from $80, then add $5. | The judge and trainer |
| Response B | The total is $72.25: add shipping to get $85, then apply 15% off. | The judge and trainer |
| Stored preference label | A | Used to prepare the teacher target and score RL attempts; not in the judge’s generation prompt |

The text below shows the model-facing content; headings are shorthand, not a byte-for-byte prompt or tokenization. **Paper actually:** Figure 3 gives the instruction-model judge the CoR instructions, and Appendix C shows the shorter prompt for the DeepSeek-distilled judge. The task in both cases is to judge text labeled A and B. [S1] [S3] [S5]

```text
Request: An item costs $80. Apply 15% off the item, then add $5 shipping.
         What is the total?
A: $73: subtract $12 from $80, then add $5.
B: The total is $72.25: add shipping to get $85, then apply 15% off.
```

- **Does the judge get both answer texts and their positions?** Yes. A/B identifies the candidates in the prompt; it does not identify which candidate is preferred. The judge does not need the chatbot names as inputs. [S1] [S3]
- **Does it see the correct verdict, a separate worked solution, or a supplied rubric when generating a judgment?** No. It sees the instruction, request, and candidate texts. The CoR prompt instructs it to generate its own solution or criteria. In supervised distillation only, the teacher’s judgment serves as target text rather than as an extra field in the judge’s prompt. [S1] [S2] [S3]
- **Can the comparison use the judge’s earlier generated text?** Yes. The model generates the judgment one token (piece of text) at a time. Each next token is conditioned on the request, both candidates, and the earlier judgment tokens. “Solve it yourself” specifies what to write first; the candidates are still visible during that step. [S1] [S3]

## Phase Walkthrough

### Phase 1: Prepare labeled response pairs

**Illustrative example:** Store the shopping request, the two answers, and the preferred label `A` as one record. [S1] [S4]

1. **Check the preference.** The discount is `0.15 × $80 = $12`, so the shopper pays `$80 − $12 + $5 = $73`. B’s arithmetic, `$85 × 0.85 = $72.25`, is correct for a different order of operations, but the request says not to discount shipping. That makes A the preferred answer in this toy record. **Paper actually:** the training examples come with preferences from existing datasets; RM-R1 does not run an arithmetic checker to create the labels. [S1] [S4]
2. **Remove sources with shortcuts.** The authors drop the entire `magpie_ultra` subset from Skywork Reward Preference 80K because its rejected replies consistently contain the special token `<im_start>`, absent from accepted replies, and the sides also differ in how many conversation turns they contain. Otherwise, a judge could learn to spot a marker instead of reading the answers. They add 8,000 sampled Code-Preference-Pairs examples and all of Math-DPO-10K. The toy pair has no such marker. [S4]
3. **Keep the label separate.** The output is a collection of labeled pairs; the grader can read the stored label, but that is not a field in the input shown to the judge. No judge weights change in this phase. [S1] [S4]

### Phase 2: Distill teacher judgments

**Illustrative example:** Suppose a teacher initially chooses B because it misses the instruction to discount only the item. [S2]

1. **Produce and correct the demonstration.** Compare the initial teacher verdict with the stored label. If they disagree, pass the example, incorrect trace, and known winner to a second teacher. A corrected toy review says shipping is added after discounting and prefers A. **Paper actually:** the authors use Claude 3.7 Sonnet for initial traces and OpenAI o3 to regenerate traces whose verdicts were wrong, about 25% of the initial traces. [S2]
2. **Make the review and verdict the target.** A compact stand-in target is `<solution>$73</solution><eval>B discounts shipping.</eval><answer>[[A]]</answer>`. The student gets the pair as input; the corrected review and winning label form the target sequence. **Paper actually:** the distillation loss sums the negative log-probabilities of the target tokens, using the preceding target tokens as context. It trains the explanation and verdict together, not just the final letter. [S1] [S2]
3. **Update the student.** Increase the likelihood of the teacher’s target text on that input. The output is a new judge checkpoint (saved model weights). The teacher models generate examples; their weights are not updated by this loss. The paper reports about **8,700** distillation examples and **one pass** over them for the instruction-model route. DeepSeek-distilled starting models skip this extra stage because they already have reasoning training. [S2] [S5]

### Phase 3: Reinforce the judge’s own verdicts

**Illustrative example:** Let the judge generate three reviews of the same shopping pair from scratch, with no teacher text or stored label in its prompt. [S3]

1. **Choose a judging procedure.** For the shopping calculation, the CoR prompt asks the judge to mark the task `Reasoning`, write a solution, compare it with A and B, and return a verdict. If the task were open-ended chat, the prompt would instead ask for request-specific criteria, their weights, and why they matter before comparing the replies. **Paper actually:** this explicit routing appears in the instruction-model prompt; the DeepSeek-distilled variant uses a shorter prompt asking for a verdict without those prescribed branches. [S3] [S5]
2. **Extract and score each verdict.** If the extracted letter matches `A`, give **+1**; otherwise give **−1**. The scorer in Eq. 8 does not grade the intermediate text. [S3]

   | Sampled review | Extracted verdict | Reward | What the reward sees |
   | --- | --- | --- | --- |
   | Correctly calculates $73 and spots B’s mistake | A | +1 | A matches the label |
   | Incorrectly treats shipping as discounted | B | −1 | B does not match |
   | Picks A only because it is shorter | A | +1 | A matches, despite the weak reasoning |

3. **Compare within the group and update.** Group Relative Policy Optimization (GRPO) uses the mean reward over all attempts on the same pair as a baseline. The toy group mean is `(1 − 1 + 1) / 3 = 1/3`. Subtracting that mean gives `+2/3, −4/3, +2/3`. Dividing by the group’s population standard deviation (about `0.943` for this example) gives relative training signals of about **+0.707, −1.414, +0.707**. **Paper actually:** Eq. 10 standardizes group rewards; Eq. 9 uses those signals in a clipped model update and penalizes drift from a fixed copy of the pre-RL judge. The resulting judge weights change; that reference copy does not. This calculation illustrates the reward signals, not the size of a weight update. [S3]
4. **Repeat across pairs.** The reported setup samples **seven judgments per pair**, not three. Appendix G reports about **64,000** RL examples for the instruction-model route and the full training dataset for the DeepSeek-distilled route. [S5]

### Phase 4: Judge a pair without training

**Illustrative example:** Reuse the shopping pair to demonstrate what the deployed judge would see, not as evidence of generalization or as a measured model output. [S1] [S3]

1. **Supply just the prompt and candidates.** Send the two answer texts with the original question. There is no stored winner, teacher trace, or training reward in this input. [S1] [S3]
2. **Generate and read the judgment.** One possible output compares the $73 and $72.25 calculations and ends with `<answer>[[A]]</answer>`. **Paper actually:** the judge generates a text sequence from which the verdict can be extracted, not a pair of independent scalar scores. The calculation in the review is text generated by the model, not an external check. [S1] [S3]
3. **Leave the weights unchanged.** This is generation with the trained judge, not another training update. The caller can keep the rationale for inspection and use A as the pairwise choice. [S1] [S3]

## Phase Comparison

| Aspect | Prepare pairs | Distill | Reinforce | Judge at inference |
| --- | --- | --- | --- | --- |
| Data | Request and two response texts from preference datasets | Selected pairs and teacher reviews | Labeled pairs and sampled judge reviews | Request and two candidate texts |
| Names and values | Text, including numbers such as $80; candidate IDs A/B | Same inputs; teacher text is the target | Same inputs; sampled reviews include A/B | Same inputs; no external reference answer |
| Preferred label | Stored in the record | Used to prepare the teacher target | Read by the reward scorer, not given to the judge | Not required |
| Objective | Keep informative comparisons and discard a known shortcut source | Predict the teacher review and verdict tokens | Improve label agreement with group-relative updates | Generate a review and choose one candidate |
| Gradient updates | No | Yes, the student judge | Yes, the judge; the reference copy stays fixed | No |
| Output | Labeled pair collection | Distilled judge checkpoint | RL-tuned judge checkpoint | Text judgment with an A/B verdict |
| Where the supervision comes from | Existing dataset preferences | Teacher-written trace plus stored winner | Match between sampled verdict and stored winner | No supervision at generation time |

Sources: preference records and cleaning [S1] [S4]; distillation [S2]; RL and inference inputs and outputs [S1] [S3] [S5].

## Key Distinctions

Scalar model: `sθ(request, one response) → score`. RM-R1: `judgeθ(request, A, B) → (review, verdict)`. For the RL update, a separate scorer computes `reward(verdict, stored label) → +1 or −1`. The two branches inside the instruction-model prompt change what the judge writes before the verdict, not the reward rule. [S1] [S3]

**Subtle point.** A pairwise label does not identify the right reasoning. The two A reviews in the toy group get the same reward even though one spots the mistake and the other relies on length. Distillation provides examples of more useful explanations, but the later outcome reward does not establish that the judge recovered a rater’s true criteria or that its rationale is correct. [S2] [S3]

## Takeaway

1. Build labeled comparisons and remove easy cues that could let a judge skip the task.
2. Teach the judge what a useful comparison looks like with example reviews.
3. Let the judge generate its own reviews and train on the part you can check: the final choice.
4. At use time, read the review and verdict separately; agreement on the winner does not validate the explanation.

## Source Locators

- S1: §1–2.1, pp. 1–4; Figure 2 and Eqs. 1–3 (model types, pairwise inputs, and generated judgment)
- S2: §2.2, p. 4, Eqs. 4–6; Appendix D, p. 17 (teacher traces and distillation objective)
- S3: §2.3–2.3.2, pp. 4–5, Figure 3 and Eqs. 7–8; Appendix E, p. 17, Eqs. 9–10 (prompt, reward, and update)
- S4: §3.1, p. 5; Appendix F.2 and Table 5, p. 18 (preference sources and cleaning)
- S5: §1, p. 2; Appendix C and Figure 6, p. 16; Appendix G, p. 19 (model variants and training scale)
