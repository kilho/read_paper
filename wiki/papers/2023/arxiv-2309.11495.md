---
schema_version: 4
id: arxiv-2309.11495
title: "Chain-of-Verification Reduces Hallucination in Large Language Models"
year: 2023
authors: [Shehzaad Dhuliawala, Mojtaba Komeili, Jing Xu, Roberta Raileanu, Xian Li, Asli Celikyilmaz, Jason Weston]
topics: []
source:
  version: v2
  url: https://arxiv.org/pdf/2309.11495v2
sources:
  S1: "§1 and Figure 1, pp. 1–2; §3, pp. 3–4"
  S2: "§2 (Related Work), pp. 2–3"
  S3: "§4.1–4.2 (Tasks and Baselines), pp. 5–6"
  S4: "§4.3, Tables 1–4 and Figure 2, pp. 6–8"
  S5: "§6 (Limitations), p. 9"
  S6: "Appendix §7 and Figure 3, p. 13"
relationships: []
---

# Chain-of-Verification Reduces Hallucination in Large Language Models

## Overview

Chain-of-Verification (CoVe) is a prompting procedure that asks a language model to draft an answer, turn claims in that draft into factual questions, answer those questions, and revise the draft. It is not a new model or an independent fact-checker: the paper uses the same language model for the draft, verification questions, answers, and revision, without search or other external tools. The authors report fewer false factual claims on several benchmarks, but the model can still repeat or introduce errors. [S1] [S5]

## What

CoVe takes a user's question and a base language model that can follow prompts. It produces an initial response, a set of questions about claims in that response, answers to those questions, and a revised response that uses the answers to find and correct inconsistencies. A verification answer is another response from the model, not evidence from an independent source. [S1]

The paper compares four ways to answer the questions. In the **joint** version, question planning and answering happen together while the original draft is still in context. In **two-step** CoVe, the model plans questions with the draft in context, then answers the questions without the draft. In **factored** CoVe, it answers each question in a separate prompt without the draft or answers to other questions. **Factor+revise** adds an explicit per-claim consistency check before composing the final answer. These are prompting and context-control choices, not different trained models. [S1]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Hallucination | A plausible-sounding factual claim that is incorrect. [S1] | CoVe aims to reduce such claims; its evaluation does not establish that every kind of error is caught. |
| Verification question | A question planned to test a factual claim in the model's draft. [S1] | Asking about one fact at a time can elicit a more accurate answer than asking for a long response. |
| Factored verification | Answering each verification question in its own prompt, with neither the original draft nor other verification answers in that prompt. [S1] | The answer is less able to copy the draft's mistake or be influenced by answers to other questions. |
| Retrieval-augmented generation | A method that retrieves documents and gives them to a model to ground its answer. [S2] | CoVe does not retrieve evidence while checking; it relies on what the same model can generate from its existing capabilities. |

## Why

**Why solve this problem?** A language model can state an incorrect fact fluently, especially about less common topics. In a long answer, multiple claims also give more opportunities for an error to survive into the final response. [S1]

**What did prior work do?** The paper groups hallucination-reduction approaches into training-time changes to model weights, generation-time checking such as confidence or consistency tests, and augmentation with external tools such as retrieval or fact-checking. It also discusses self-critique and multi-model cross-examination. These approaches either change the model, use a different checking signal, or bring in evidence beyond the model's own answer. [S2]

**What does this paper do differently, and why?** CoVe uses the same model to decompose its answer into targeted factual questions, then controls what information the model sees when it answers them. In particular, two-step and factored versions withhold the draft during question answering, reducing a direct route for the model to repeat its own error. The trade-off is that an answer produced without the draft can still be wrong: CoVe has no external source to resolve what the model does not know. [S1] [S2] [S5]

## When

A team comparing language-model prompts for factual question answering or biography writing could use CoVe as an inference-time baseline: generate a response, check its claims through separate questions, and compare the revised response with the unmodified model output. In the paper's experiments, the base model was Llama 65B with greedy decoding and task-specific few-shot examples. Results therefore show what those prompts did for that model and those tasks, not what a current model or a different domain will do. [S3] [S4]

The evaluation covers list answers derived from Wikidata and Wikipedia categories, closed-book MultiSpanQA, and biographies scored with FACTSCORE, whose automatic evaluator uses retrieval. CoVe improved measured factual precision on these tasks, but it does not establish that the revised answer is true in a new use case. Check consequential claims against reliable sources, especially for rare facts, reasoning errors, opinions, or tasks unlike the paper's benchmarks. [S3] [S4] [S5]

## How

1. **Draft:** Answer the user's query normally. The draft is both the initial result and the source of claims to inspect. [S1]
2. **Plan checks:** Read the query and draft, then form questions about its factual claims. Questions need not copy the wording of the original claims. [S1]
3. **Answer checks:** Ask the model to answer the planned questions. In the two-step variant, the answer prompt includes the questions but not the draft. In factored CoVe, each question gets a separate prompt, so neither the draft nor other answers can condition that answer. [S1]
4. **Compare and revise:** Use the question-answer pairs to identify disagreements with the draft, then generate a revised response. Factor+revise makes the comparison explicit by checking each original fact against its verification answer before composing the final response. [S1]

## Worked Example

**Paper example:** In Figure 3, the draft says the Mexican–American War ran from 1846 to 1848 and followed the U.S. annexation of Texas in 1845; it also says Texas had de facto seceded in the 1835 Texas Revolution. CoVe asks, among other questions, when Texas seceded from Mexico. The model answers 1836, which conflicts with the draft's 1835 claim. In the factor+revise example, the model marks that part inconsistent and the final response drops it while retaining the other claims. [S6]

![Paper Figure 3: CoVe checks a Mexican–American War draft, flags the 1835 Texas secession date after answering 1836, and omits that detail from the final response.](arxiv-2309.11495.png)

*Figure 3 (p. 13) shows the first two checks agreeing with the draft while the Texas secession date is marked inconsistent and left out of the final response. The paper's caption says: “For longform generation, the Chain-of-Verification (CoVe) Factor + Revise method is the most effective in our longform generation experiments. CoVe Factor + Revise has the model independently identify (cross-check) which facts are consistent with its executed verifications (indicated by tickmark and crosses in the figure). With this extra step we aim to disregard the inconsistent facts and use the consistent facts to regenerate the response.” [Source figure](https://arxiv.org/pdf/2309.11495v2#page=13).*

This example shows how a disagreement can prompt a revision; it does not show that the answer was checked against a historical source. Both the verification answer and the revision come from the language model. A real user who needs reliable history would still need to consult an independent source. [S1] [S5] [S6]

## Differentiators

- **Measured reduction can come with fewer claims.** On Wikidata list questions, Llama 65B's few-shot precision rose from 0.17 to 0.36 with two-step CoVe, while its average number of correct listed entities fell from 0.59 to 0.38 and incorrect entities from 2.95 to 0.68. For long biographies, FACTSCORE rose from 55.9 to 71.4 with factor+revise, while the average number of facts fell from 16.6 to 12.3. The revised answers were more precise by these measures, but also shorter in factual content. [S4]
- **Factored context control matters.** Across the list tasks, two-step or factored variants outperformed joint CoVe; for MultiSpanQA, factored CoVe raised F1 from 0.39 for the few-shot baseline to 0.48. The authors attribute the gains to reducing the influence of the original answer during verification. [S1] [S4]
- **A self-check is not independent verification.** The paper does not use retrieval during CoVe's checking steps and says remaining improvements are limited by the model's own knowledge and capabilities. The authors propose tool use, such as retrieval, as a likely useful extension rather than a tested component. [S1] [S5]
- **The tested error scope is narrow.** The authors evaluate directly stated factual inaccuracies and note that errors in reasoning or opinions are not addressed. CoVe reduces but does not eliminate errors, and its extra prompts and generated tokens add computational expense. [S5]

## Relationships

No typed relationships to existing wiki entries have been established. [S2]

## Source Locators

- S1: §1 and Figure 1, pp. 1–2; §3, pp. 3–4
- S2: §2 (Related Work), pp. 2–3
- S3: §4.1–4.2 (Tasks and Baselines), pp. 5–6
- S4: §4.3, Tables 1–4 and Figure 2, pp. 6–8
- S5: §6 (Limitations), p. 9
- S6: Appendix §7 and Figure 3, p. 13

## FAQ
