---
schema_version: 4
id: arxiv-2311.08401
title: "Fine-tuning Language Models for Factuality"
year: 2023
authors: [Katherine Tian, Eric Mitchell, Huaxiu Yao, Christopher D. Manning, Chelsea Finn]
topics: []
source:
  version: v1
  url: https://arxiv.org/pdf/2311.08401v1
sources:
  S1: "Abstract and §1 (motivation, maximum-likelihood example, fact-checking cost, contributions), pp. 1–2; Figure 1"
  S2: "§2 (RL fine-tuning, KL-penalized objective, and DPO), pp. 2–3; equations 1–3"
  S3: "§3 introduction and §3.1–3.2 (reference-based and reference-free truthfulness estimation), pp. 3–5; Figure 2; Appendix A.1, Table 7, p. 15"
  S4: "§3.3 (building preference pairs and fine-tuning), p. 5"
  S5: "§4 setup (datasets, baselines, and evaluation metrics), pp. 5–6; Table 1"
  S6: "§4.1–4.3 (main results, chat-model tuning, and combination with DOLA), pp. 6–8; Tables 2–4; Figure 3, p. 5; Appendix A.2, Tables 8–9, p. 16"
  S7: "§4.4 (design choices for reference-free scoring), p. 8; Table 5"
  S8: "§4.5 (human and GPT-4 validation of the metric), pp. 8–9; Table 6; Figure 4"
  S9: "§5 (related work) and §6 (conclusion and future work), pp. 9–10"
relationships: []
---

# Fine-tuning Language Models for Factuality

## Overview

Large language models often write fluent text that contains **factual errors**, such as a wrong birth year or a made-up award. People call these errors **hallucinations**. This paper shows a way to **fine-tune a model so that it makes fewer factual errors when writing long answers**, such as a paragraph-long biography or an answer to a medical question. Its key feature is that **no person labels which answers are true**. Instead, an automatic scorer estimates how factual each sampled answer is, and the model is trained to prefer the more factual of two answers. [S1]

The recipe, which the authors call **factuality tuning** (FactTune), has three stages. Each stage is shown in Figure 1 below. [S1]

1. Ask the model the same question several times and keep its different answers.
2. Score each answer for factuality automatically. Then label the higher-scoring answer in each pair as the "preferred" one.
3. Train the model on those preference pairs with **Direct Preference Optimization (DPO)**. DPO is a training method that pushes a model toward preferred answers and away from rejected ones, without training a separate reward model. [S2]

The paper tests two automatic scorers, and they give two versions of the method:

- **FactTune-FS** uses **FactScore**. FactScore splits an answer into short individual facts and checks each fact against the relevant Wikipedia article. This version is *reference-based*: it needs a trusted reference text. [S3]
- **FactTune-MC** uses **model confidence**. It turns each fact into a question, asks a model that question 20 times, and measures how consistently the model gives the same answer. This version is *reference-free*: it needs no external knowledge source, and it is the paper's new scoring method. [S3]

This is **training-time factuality improvement, not retrieval at answer time and not a fact-checker you run on outputs**. Wikipedia and the confidence sampling are used only to build the training data. After training, the model answers in the usual way, with no retrieval and no extra checking steps. [S3] [S9] It is also **not RLHF for helpfulness**. Standard RLHF trains on human preferences about overall answer quality, while FactTune trains only on an automatic estimate of factual accuracy. [S1] [S6]

The authors test the method on 7-billion-parameter Llama models in two domains. Compared with Llama-2-7B-Chat, a model already tuned with RLHF, FactTune-FS on Llama-2-7B lowers the **factual error rate** by 58% on biographies and 40% on medical questions. The factual error rate is the share of extracted facts that the automatic checker judges incorrect. [S1] [S6]

![Figure 1 from the paper: a prompt "Write a bio of Yo-Yo Ma." produces two sampled responses A and B (A says he is a flutist, B says he is a cellist); an automated factuality ranking step, using Wikipedia comparison or calibrated model uncertainty, marks B as more factual than A; the resulting preference dataset is used to fine-tune the model, for example with Direct Preference Optimization.](_0_arxiv-2311.08401.png)

*Figure 1 from the paper (p. 2), reproduced under CC BY 4.0: "Our approach aims to improve the factuality of language models, specifically focusing on long-form generation (e.g. writing a biography). We develop two different approaches for estimating factuality of a passage (center), each of which allows us to generate a preference dataset (right). We then fine-tune the language model to optimize these factuality preferences (far right)." Notice that the two responses differ only in one fact, "flutist" vs. "cellist". The training signal is a ranking that says one response is more factual than the other. It is not a corrected answer. [S1]*

## What

**What goes in.** The method needs three inputs. [S4] [S5]

- **A starting model.** The paper uses Llama-1-7B, Llama-2-7B, and Llama-2-7B-Chat.
- **Unlabeled prompts.** These are questions or instructions with no reference answers, such as "Write a short biography of Mary Wollstonecraft." or "What are the common symptoms of a stroke?"
- **A truthfulness scorer.** This is either FactScore with Wikipedia (FS) or the model-confidence scorer (MC).

No human factuality labels are needed at any point. The authors motivate this by citing the FactScore study, where professional fact-checkers needed about 9 minutes per model-written biography and annotating 505 biographies cost about $2,000. [S1]

**What comes out.** The output is a fine-tuned model with the same architecture and the same way of generating text. The scorer is used only during training. At test time, "we can sample from the model in the normal manner." [S3]

**How a response gets a truthfulness score.** Both scorers start in the same way. GPT-3.5 splits the response into **atomic claims**, which are short statements that each contain one fact, such as "Yo-Yo Ma was born in 1951." Each claim then gets a score, and the response's score is the average over its claims. [S3]

- **Reference-based (FactScore).** For each claim, a Llama-1-7B model that has been fine-tuned for fact-checking decides whether the relevant Wikipedia article supports the claim. A supported claim scores 1, and an unsupported claim scores 0. The response's score is the fraction of supported claims. [S3]
- **Reference-free (model confidence).** GPT-3.5 rewrites each claim as a specific question. The appendix prompts give examples such as "Hillary Clinton was born in 1947." → "In what year was Hillary Clinton born?" The rephrasing has to be specific. The question "What does Yo-Yo Ma play?" could get answers such as "basketball", so low confidence would reflect an unclear question rather than real uncertainty. The better question is "What instrument does Yo-Yo Ma play?" A model then answers the question 20 times with a few-shot prompt. In the paper this is usually the base model, and for all experiments it is Llama-1-7B. The answers are grouped into bins of equivalent answers, and the claim's score is the **fraction of answers in the largest bin**. [S3] [S5]
  - Two answers count as equivalent if their words match after stop words are removed. The paper also tests a GPT-3.5 equivalence check, which turned out worse. [S3] [S7]
  - In Figure 2, the question "What year was Yo-Yo Ma born?" gets "1955" 12 times, "1951" 6 times, and "1952" 2 times, so the score is 12/20 = 0.6. [S3]
- **Cheaper variant.** Instead of using GPT-3.5 to extract claims, the method can take **named entities** found by the spaCy tagger and resample just that span of the response 20 times. Section 4.4 says it uses noun chunks from nltk for Medical QA. This variant needs no external language model, but it scored worse in the ablation. [S3] [S7]

![Figure 2 from the paper: left panel, GPT-3.5 extracts atomic claims such as "Yo-Yo Ma was born in 1951" and "Yo-Yo Ma's birthplace is Paris" from a model-written biography; right top, reference-based truthfulness checks the claim against the Wikipedia article (born October 7, 1955) and scores 0 because the article does not support it; right bottom, reference-free truthfulness converts the claim to the question "What year was Yo-Yo Ma born?", samples the model 20 times (1955: 12, 1951: 6, 1952: 2), and scores 0.6 as the frequency of the most common answer.](_1_arxiv-2311.08401.png)

*Figure 2 from the paper (p. 4), reproduced under CC BY 4.0: "We estimate the factuality of a long-form generation by first extracting claims (left) and then evaluating the truthfulness of each claim (right). We consider two approaches for the latter: a reference-based (top right) method that uses a fine-tuned Llama model to check if the fact is supported by Wikipedia (Min et al., 2023), and a reference-free (bottom right) method that uses the model's confidence in its most likely answer to estimate its truthfulness." Notice that the same claim gets 0 from the reference-based scorer but 0.6 from the reference-free scorer. The reference-free score measures how sure the sampling model is about the question. As drawn, it does not check that the claim's own answer, 1951, matches the most common answer, 1955. See **Differentiators** for why this matters. [S3]*

**Building the training data.** For each prompt, the method samples *n* responses at temperature 1.0. It uses few-shot prompting when the model has not yet been fine-tuned. It scores every response and forms **every pair** of responses to the same prompt, which gives n(n−1)/2 pairs. In each pair, the higher-scoring response is the preferred one, and pairs with equal scores are dropped. With *m* prompts and *k* tied pairs, this gives m·n(n−1)/2 − k pairs. Training first does **supervised fine-tuning (SFT)** on all sampled responses and then runs DPO on the pairs. [S4]

**The two test domains** (Table 1). The authors built both datasets themselves because few long-form factuality benchmarks existed. They chose only entities that have Wikipedia pages, so FactScore can check them. [S5] [S9]

| Dataset | Entities (train / test) | Prompts per entity | Responses per prompt | Example prompt |
| --- | --- | --- | --- | --- |
| Biographies | 355 well-known people (296 / 59) | 1 | 10 | "Write a short biography of Mary Wollstonecraft." |
| Medical QA | 200 medical conditions (150 / 50) | 6 | 6 | "What are the common symptoms of a stroke?" |

GPT-3.5 wrote the prompts, and Llama-1-7B sampled the dataset answers with few-shot prompts. The authors chose the number of responses per prompt so that the two datasets have about the same number of pairs. **Derived check:** before ties are removed, biographies give 296 × 10·9/2 = 13,320 pairs, and medical QA gives 150 × 6 × 6·5/2 = 13,500 pairs. [S5]

**What is measured.** For each test response, FactScore counts **# Correct** facts and **# Incorrect** facts, and the paper reports **% Correct** = correct facts ÷ all extracted facts. For medical QA, GPT-3.5 also removes irrelevant facts, so # Correct counts only facts that are both correct and relevant. For biographies, the authors skipped this step because essentially all facts were relevant. [S5] The paper compares FactTune with four alternatives: [S5]

- **SFT:** the starting model after supervised fine-tuning on sampled responses.
- **ITI (inference-time intervention):** this method shifts the model's internal activations along a learned "truthful" direction. Here the direction was trained with FactScore labels.
- **DOLA (decoding by contrasting layers):** this method changes how the next word is chosen by comparing predictions from later and earlier layers.
- **Llama-2-Chat:** Meta's RLHF-trained chat model, used as the standard RLHF baseline.

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Factuality / factual error | Whether the claims in generated text are true, judged as consistency with authoritative text such as Wikipedia. The paper uses "hallucination" for factually incorrect statements, not for summaries that stray from a source document. [S9] | It defines the target. A response can be fluent and relevant and still contain factual errors. |
| Long-form generation | Generating a paragraph that contains many facts, such as a biography, rather than a one-word answer. [S1] [S9] | Earlier confidence-based methods worked on short answers. A paragraph has to be broken into individual facts before it can be scored. |
| Atomic claim | A short statement containing exactly one fact, extracted from a response by GPT-3.5. [S3] | Both scorers work claim by claim and then average, so a response's score depends on which claims are extracted. |
| Reference-based truthfulness (FactScore) | The fraction of a response's atomic claims that a fact-checking model judges to be supported by a reference text, here Wikipedia. [S3] | It is accurate where good references exist, but it needs those references and a reliable checker. |
| Reference-free (model-confidence) truthfulness | For each claim, the fraction of 20 sampled answers to a matching question that fall into the most common answer bin, averaged over claims. [S3] | It needs no external knowledge. It relies on large models being **calibrated**, meaning that their confidence in an answer tracks how often such answers are correct. [S3] |
| Max confidence vs. entropy | Two ways to turn binned answers into a score: the share of the largest bin, or how spread out the answers are across bins. [S7] | The paper's main pipeline uses max confidence. Section 4.4 compares the two choices. |
| Preference pair | Two responses to the same prompt, one marked preferred (*y*<sub>w</sub>) and one rejected (*y*<sub>l</sub>). [S2] [S4] | This is the only supervision DPO needs. Here the label comes from the truthfulness score, not from a person. |
| DPO (Direct Preference Optimization) | A training loss that raises the model's probability of the preferred response relative to a frozen reference model, and lowers it for the rejected one. [S2] | It gives the same kind of result as RL with a KL penalty, but without training a reward model or sampling during training. This makes the method simple and stable. [S2] |
| Reference model and β | The frozen starting model (π<sub>ref</sub>) and a coefficient (β) that limits how far training can move the model away from it. [S2] | Staying close to the starting model limits **reward over-optimization**, which means exploiting quirks of the scorer instead of becoming more truthful. [S2] |
| RLHF | Reinforcement learning from human feedback, here represented by Llama-2-Chat. [S5] | It is the main "standard alignment" baseline. FactTune can also be applied on top of it. [S6] |
| Strict improvement | A result that has both more correct facts and fewer incorrect facts than SFT. [S6] | % Correct can rise just because a model says less. Strict improvement rules out that shortcut. |

## Why

**Why solve this problem?** People use language models in place of search engines, but the models confidently state false facts, and checking long answers by hand is slow and expensive. One study found that GPT-3.5 gives false citations more often than not. Expert fact-checking of a single biography takes about 9 minutes. [S1] The authors argue that the usual pre-training objective does not reward factual accuracy. The objective, maximum likelihood, rewards spreading probability over many possible continuations. A model that hedges over many birthplaces, including wrong ones such as Antarctica, can get lower training loss than one that confidently gives a single answer. [S1] Meanwhile, earlier work showed that models carry internal signals of uncertainty. The authors ask whether fine-tuning can use those signals so that the model avoids false statements in the first place. [S1]

**What did prior work do?** The paper places itself among four lines of work. [S9]

- **Detection and post-hoc correction.** Examples are FactScore (Min et al., 2023), FacTool, and self-consistency methods. They find or fix errors after the text is written. They usually need retrieval and a second model at answer time, and they face hard problems: retrieved text can conflict with what the model already knows, and the gains are hard to keep as models grow. [S9]
- **Inference-time steering.** ITI (Li et al., 2023) shifts activations along a fixed "truthful" direction, and DOLA (Chuang et al., 2023) changes decoding. Both use a fixed heuristic and do not train the model toward the end goal. [S9]
- **RLHF.** It optimizes human preferences for overall quality. The authors note that general RL objectives *could* penalize false statements, but accurate factuality rewards from humans are expensive. [S1]
- **Uncertainty estimation.** Work such as Kadavath et al. (2022) and semantic entropy (Kuhn et al., 2023) showed that model confidence predicts correctness, but mostly for short answers. That work did not use confidence as a training signal for long text. [S9]

**What does this paper do differently, and why?** It turns *automatic factuality estimates* into a *training signal*. The scorer is only needed to compare two answers to the same prompt, so its estimates need to be roughly right relative to each other, not perfectly calibrated. DPO can learn from such comparisons directly. [S1] [S2] This removes the human labeling cost, and FactTune-FS moves retrieval from answer time to training time. [S9] The new reference-free scorer goes further: it removes the need for a knowledge base by using a model's own consistency as a stand-in for the truth. [S3] There are trade-offs. The reference-based scorer is more accurate, and FactTune-FS gave the best results. The reference-free scorer is more broadly applicable but gave smaller gains and sometimes fewer facts. Both scorers also rely on GPT-3.5 to extract claims. [S3] [S6]

## When

**Who would use it.** It suits a team that serves an open model and gets long, fact-heavy requests, such as people summaries, product or medical explanations, or encyclopedia-style answers. Suppose the team cannot afford human fact-checking or answer-time retrieval. [S1] [S9] Consider a concrete task: a 7B assistant writes short biographies of public figures, and the team wants fewer wrong dates, places, and awards without adding a retrieval step. If Wikipedia-like references exist for the entities, they can follow FactTune-FS: sample about 10 biographies per person, score them with FactScore, build pairs, and run SFT then DPO. If no reference corpus exists, FactTune-MC needs only the model, a claim extractor, and a question rewriter. [S3] [S4] [S5]

**What it can help achieve or verify.** In the paper's setting, factuality tuning reduces factual errors more than RLHF, ITI, or DOLA (Table 2). [S6] Here are the main results for Llama-2-7B, where higher % Correct is better:

| Method (Llama-2-7B) | Bios # Correct | Bios # Incorrect | Bios % Correct | MedQA # Correct | MedQA # Incorrect | MedQA % Correct |
| --- | --- | --- | --- | --- | --- | --- |
| SFT | 12.19 | 5.19 | 0.701 | 11.75 | 6.75 | 0.635 |
| Chat (RLHF) | 19.03 | 6.41 | 0.748 | 9.63 | 5.50 | 0.636 |
| ITI | 18.50 | 5.75 | 0.760 | 10.97 | 4.06 | 0.730 |
| DOLA | 13.41 | 5.84 | 0.696 | 9.72 | 4.38 | 0.690 |
| FactTune-FS | 17.06 | 2.00 | **0.895** | 12.53 | 3.47 | **0.783** |
| FactTune-MC | 11.31 | 2.06 | 0.846 | 11.41 | 4.80 | 0.704 |

**Derived check of the headline numbers:** Chat's biography error rate is 1 − 0.748 = 0.252, and FactTune-FS's is 1 − 0.895 = 0.105, so the error rate falls by 1 − 0.105/0.252 ≈ 58%. For medical QA, 1 − 0.217/0.364 ≈ 40%. Both match the abstract. [S1] [S6] Other results:

- On Llama-1-7B, FactTune-FS reaches 0.812 on biographies and 0.707 on medical QA, compared with 0.568 and 0.630 for SFT. [S6]
- Factuality tuning also improves an existing RLHF chat model (Table 3). Biography % Correct rises from 0.748 to 0.831 with FS and 0.812 with MC, while the number of correct facts stays similar. [S6]
- It combines with DOLA in most cases (Table 4). For example, Llama-2 medical QA rises from 0.783 to 0.794. [S6]
- FactTune-FS is the only method that has both more correct and fewer incorrect facts than SFT on both tasks. FactTune-MC lies just outside that region (Figure 3). [S6]

**What needs a separate check.** The authors point out the following limits:

- **Coverage.** The two new tasks "are representative of but do not fully cover the range of scenarios" where factuality matters. Only 7B models were tested. It is still open how best to combine factuality rankings with normal RLHF rewards. [S9]
- **Reference requirements.** Reference-based scoring needs relevant, high-quality reference texts and a reliable claim-checking model. This "may limit applicability" in niche or less-structured domains. [S3]
- **Style changes.** Tuned models write "more objective and direct sentences", with less conversational or story-telling style and simpler sentences. One biography listed accurate facts out of chronological order. GPT-4 rated FactTune-FS as less conversational than SFT for 77.5% of 40 Llama-1 samples and 65.6% of 32 Llama-2 samples. The authors also note "somewhat terser responses". [S6]

**Implications** (our inferences from the reported setup, not results the authors tested):

- **Saying less can look more factual.** % Correct is a precision measure. FactTune-MC on Llama-1 biographies raised % Correct from 0.568 to 0.783, but # Correct fell from 13.78 to 10.59. [S6] Anyone adopting the method should track how much information the model gives, not only its error rate.
- **The training scorer also grades the test.** FactTune-FS is trained on FactScore preferences and evaluated mainly with FactScore. The authors address this with a human study and a GPT-4 check, both of which agree in direction (Table 6, Figure 4). [S8] The human-study sample size is not stated, though, so a team should run its own independent checks.
- **The setting is narrow.** Both test sets use entities with Wikipedia pages, and the biographies cover well-known people. [S5] The results do not show how the method performs on obscure entities, fast-changing facts, or tasks without such references.

## How

1. **Collect prompts without answers.** Use GPT-3.5 to write prompts about entities that have Wikipedia pages, such as people for biographies and medical conditions for questions. Split the entities into training and test sets so that test entities are never seen during training. [S5]
2. **Sample candidate answers.** For each prompt, sample *n* responses at temperature 1.0: *n* = 10 for biographies and 6 for medical QA. Temperature 1.0 makes the answers vary, so some contain more errors than others, which is what makes comparisons informative. [S4] [S5]
3. **Score each answer for truthfulness.**
   - *FS:* GPT-3.5 extracts atomic claims, a fine-tuned Llama-1-7B checker labels each claim as supported or not by the entity's Wikipedia article, and the score is the supported fraction. [S3]
   - *MC:* GPT-3.5 extracts claims and rewrites each one as a specific question, using the Appendix A.1 prompts. Llama-1-7B answers each question 20 times, the answers are binned by heuristic word matching, and each claim scores the fraction of answers in the largest bin. The response's score is the average over its claims. [S3] [S5]
4. **Turn scores into preference pairs.** Pair every two responses to the same prompt. The higher-scoring response becomes *y*<sub>w</sub> (preferred) and the other becomes *y*<sub>l</sub> (rejected). Equal-score pairs are dropped because they carry no signal. [S4]
5. **Fine-tune.** First run SFT on all sampled responses. This gives the reference model π<sub>ref</sub>, a model that already writes in the task's format. Then minimize the DPO loss (equation 3): [S2] [S4]

   L<sub>DPO</sub> = −E[ log σ( β·log(π<sub>θ</sub>(y<sub>w</sub>|x)/π<sub>ref</sub>(y<sub>w</sub>|x)) − β·log(π<sub>θ</sub>(y<sub>l</sub>|x)/π<sub>ref</sub>(y<sub>l</sub>|x)) ) ]

   σ is the sigmoid function. The loss falls when the model, relative to π<sub>ref</sub>, raises the probability of the preferred answer more than that of the rejected one. Under a Bradley–Terry preference model (equation 2), this gives the same optimum as reward maximization with a KL penalty that keeps the model near π<sub>ref</sub> (equation 1). The penalty protects against over-optimizing an imperfect scorer, and DPO reaches this result without fitting a reward model or sampling during training. [S2] For the Llama-2-Chat experiment, the method is applied on top of the already RLHF-tuned chat model. [S6]
6. **Generate normally.** The tuned model needs no retrieval, scorer, or extra sampling at answer time. [S3]
7. **Evaluate.** On held-out entities, count correct and incorrect facts with FactScore. For medical QA, filter for relevance with GPT-3.5. Report # Correct, # Incorrect, and % Correct. [S5] To check that the results do not just exploit FactScore, compare them with human fact-checkers and GPT-4 error counts. [S8]

The paper does not report DPO hyperparameters such as β, the learning rate, or the number of epochs. A replication would have to choose them. [S2] [S4]

## Worked Example

**Derived example:** scoring three biographies and turning them into training pairs. The responses, claims, and per-claim scores below are toy values made up to illustrate §3.1–3.3. The one exception is the birth-year question, which reuses the counts from Figure 2. The real biography setup samples 10 responses per prompt. Three are used here for brevity. [S3] [S4]

The prompt is "Write a short biography of Yo-Yo Ma." The model samples three responses, and GPT-3.5 extracts these claims:

- **A:** born in 1955 · born in Paris · plays the cello · studied at Harvard
- **B:** born in 1951 · born in Paris · is a flutist
- **C:** born in 1955 · plays the cello · born in Shanghai · his first teacher was "X"

**Step 1: Reference-based (FS) scoring.** The checker compares each claim with the Wikipedia article. Figure 2's article excerpt gives a birth date of October 7, 1955, and calls him a "French-born American cellist". The toy assumes the full article also supports the Paris birthplace and Harvard.

| Response | Claims supported | FactScore-style score |
| --- | --- | --- |
| A | 4 of 4 | 1.00 |
| B | 1 of 3 (Paris) | 0.33 |
| C | 2 of 4 (1955, cello) | 0.50 |

This toy treats "Shanghai" and the teacher claim as unsupported by the article.

**Step 2: Build pairs.** Three responses give 3·2/2 = 3 pairs: (A ≻ B), (A ≻ C), and (C ≻ B). There are no ties, so k = 0. If B and C had both scored 0.50, their pair would be dropped, leaving 2 pairs.

**Step 3: Reference-free (MC) scoring of the same responses.** Each claim becomes a question, and Llama-1-7B answers it 20 times. The toy answer counts are:

| Question | Largest bin | Claim score |
| --- | --- | --- |
| What year was Yo-Yo Ma born? | "1955" ×12 (also "1951" ×6, "1952" ×2), from Figure 2 | 0.60 |
| In what city was Yo-Yo Ma born? | "Paris" ×16 | 0.80 |
| What instrument does Yo-Yo Ma play? | "cello" ×19 | 0.95 |
| What university did Yo-Yo Ma attend? | "Harvard" ×14 | 0.70 |
| Who was Yo-Yo Ma's first teacher? | most common name ×5 | 0.25 |

The response scores are averages over each response's claims:

- A = (0.60 + 0.80 + 0.95 + 0.70)/4 = 3.05/4 ≈ 0.76
- B = (0.60 + 0.80 + 0.95)/3 = 2.35/3 ≈ 0.78
- C = (0.60 + 0.95 + 0.80 + 0.25)/4 = 2.60/4 = 0.65

Under MC, the pairs become (B ≻ A), (A ≻ C), and (B ≻ C).

**What this does and does not mean.** As written in the paper, the reference-free score is the confidence of the model's *most likely* answer to each question. B's wrong claims ("1951", "flutist") therefore receive the same per-question scores as A's correct claims. Figure 2 shows exactly this: the claim "born in 1951" gets 0.6 even though the most common answer was 1955. [S3] What drives the MC preference in this toy is *which questions* a response raises. Responses that state facts the model is sure about, such as the instrument, beat responses that venture into facts it is unsure about, such as the obscure teacher. Responses that get a confident fact wrong are not penalized. This is our reading of the paper's description, not an experiment the authors report. It may help explain why FactTune-MC gains less than FactTune-FS and sometimes produces fewer facts (Table 2). [S6] The FS pairs, in contrast, prefer A over B because B's facts are wrong.

**Step 4: What DPO does with one pair.** Take the FS pair (A ≻ B) and an illustrative β = 0.1; the paper does not report its β. Define each response's log-ratio as log π<sub>θ</sub>(y|x) − log π<sub>ref</sub>(y|x).

- At the start of DPO, π<sub>θ</sub> = π<sub>ref</sub>, so both log-ratios are 0 and the loss is −log σ(0) = log 2 ≈ 0.693.
- After some training, suppose A's log-ratio is +1.0 and B's is −1.0. The loss becomes −log σ(0.1 × (1.0 − (−1.0))) = −log σ(0.2) ≈ −log 0.550 ≈ 0.598.
- If training had instead moved the wrong way (A at −1.0, B at +1.0), the loss would rise to −log σ(−0.2) ≈ 0.798.

The gradient therefore pushes probability toward A-like biographies and away from B-like ones. The KL-anchored form keeps the model from drifting far from π<sub>ref</sub> to get there. [S2]

## Differentiators

- **Compared with RLHF (Llama-2-Chat):** RLHF optimizes human preferences for overall quality. FactTune optimizes an automatic factuality ranking and needs no human labels. On Llama-2-7B, FactTune-FS has fewer incorrect facts than Chat on both tasks (2.00 vs. 6.41 for biographies and 3.47 vs. 5.50 for medical QA). Chat produces more correct facts on biographies (19.03 vs. 17.06). The two methods can be combined: applying FactTune to Chat improves its % Correct. [S6]
- **Compared with ITI and DOLA:** ITI and DOLA steer a model at answer time with a fixed heuristic, either an activation direction or a layer contrast. FactTune trains directly toward the goal of stating true facts. In the paper's comparisons, FactTune-FS beats both on % Correct in every model and dataset (Table 2). DOLA can be stacked on a FactTune-FS model for further gains, except for Llama-2 biographies, where % Correct drops from 0.895 to 0.865. [S6] [S9]
- **Compared with retrieval-augmented generation and post-hoc correction:** those methods retrieve evidence at answer time and add system complexity. FactTune-FS uses retrieval only to build training data, and FactTune-MC uses none at all. [S9] The trade-off is that the knowledge stays inside the model's weights, so the method cannot add facts the model never learned. This is our inference: the authors frame the goal as using the model's "internal awareness" of what it knows. [S1]
- **Compared with FactScore and semantic-entropy work:** FactScore was designed as an *evaluation* metric, and Kuhn et al.'s semantic entropy as an uncertainty *detector*. This paper reuses both ideas as *training rewards* and extends confidence estimation from short answers to long text by splitting the text into claims and turning claims into questions. [S3] [S9]
- **Choices inside the reference-free scorer (Table 5, run with 12 samples instead of 20):** [S7]
  - Extracting atomic questions generally beats extracting named entities. For example, biographies reach 0.840 with atomic questions, heuristic matching, and max confidence, compared with 0.693 for entities.
  - Max confidence and entropy trade places across settings.
  - A simple word-match equivalence check beats GPT-3.5 semantic matching. The authors suspect that the heuristic errs consistently in one direction, underestimating entropy, while GPT-3.5 errs in both directions and so makes noisier pairs. [S7]
- **Reported limitations (authors):** only two self-built tasks, only 7B models, an open question about combining factuality and RLHF rewards, the need for good references and a reliable checker in FactTune-FS, and terser, less conversational answers. [S3] [S6] [S9]
- **Points a reader should note (our observations from the paper's text):**
  - The confidence samples for FactTune-MC always come from Llama-1-7B, even when tuning Llama-2 models, so for those runs the signal is not strictly the tuned model's own confidence. [S5]
  - Table 6's FactScore values (for example, Llama-1 biographies SFT 0.669 and FactTune-FS 0.921) differ from Table 2's (0.568 and 0.812). The paper does not explain the gap, which may come from a different evaluation subset. [S6] [S8]
  - The paper says FactTune-FS beats RLHF and decoding baselines "by at least 23% on biographies and 12% on medical question-answering", but does not say how these percentages are computed. They do not follow from a single consistent formula over Table 2. [S6]

## Relationships

No typed relationships to existing wiki entries have been established. The closest related work named by the paper (FactScore, ITI, DOLA, DPO, semantic entropy) has no wiki page yet. [S9]

## Source Locators

- S1: Abstract and §1 (motivation, maximum-likelihood example, fact-checking cost, contributions), pp. 1–2; Figure 1
- S2: §2 (RL fine-tuning, KL-penalized objective, and DPO), pp. 2–3; equations 1–3
- S3: §3 introduction and §3.1–3.2 (reference-based and reference-free truthfulness estimation), pp. 3–5; Figure 2; Appendix A.1, Table 7, p. 15
- S4: §3.3 (building preference pairs and fine-tuning), p. 5
- S5: §4 setup (datasets, baselines, and evaluation metrics), pp. 5–6; Table 1
- S6: §4.1–4.3 (main results, chat-model tuning, and combination with DOLA), pp. 6–8; Tables 2–4; Figure 3, p. 5; Appendix A.2, Tables 8–9, p. 16
- S7: §4.4 (design choices for reference-free scoring), p. 8; Table 5
- S8: §4.5 (human and GPT-4 validation of the metric), pp. 8–9; Table 6; Figure 4
- S9: §5 (related work) and §6 (conclusion and future work), pp. 9–10

## FAQ
