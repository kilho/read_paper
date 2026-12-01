---
schema_version: 4
id: arxiv-2503.09516
title: "Search-R1: Training LLMs to Reason and Leverage Search Engines with Reinforcement Learning"
year: 2025
authors: [Bowen Jin, Hansi Zeng, Zhenrui Yue, Jinsung Yoon, Sercan Ö. Arık, Dong Wang, Hamed Zamani, Jiawei Han]
topics: []
source:
  version: v5
  url: https://arxiv.org/pdf/2503.09516v5
sources:
  S1: "§1–2, pp. 1–3 (motivation and prior work)"
  S2: "§3.1, pp. 3–5; Figure 1, p. 4; Appendix A, p. 15 (training objective and masking)"
  S3: "§3.2–3.4, pp. 5–6; Table 1, Algorithm 1, and Eq. 4 (search loop, prompt, and reward)"
  S4: "Abstract, p. 1; §4.1–4.4, pp. 6–8; Table 2, p. 8; Appendix B, pp. 15–16 (setup and main results)"
  S5: "§5.1–5.4, pp. 8–9; Tables 3–4; §6, p. 10 (training comparisons and scope)"
  S6: "Appendix J, Tables 18 and 20, pp. 29 and 31 (query retry and misleading retrieval)"
relationships:
  - paper: arxiv-2508.19201
    type: related_to
    reason: "Both train or study models that act on tool output during reasoning; Search-R1 uses document retrieval for factual QA, whereas Understanding Tool-Integrated Reasoning uses Python for math and studies a separate incentive for earlier tool use."
---

# Search-R1: Training LLMs to Reason and Leverage Search Engines with Reinforcement Learning

## Overview

Search-R1 trains a language model to decide **when to look something up, what to search for, and when to stop**. A question may require facts that are missing from the first search: to compare two people’s ages, the model can look up one person and then search for the other. The search engine supplies passages; the model reads them and decides what to do next. During training, the model learns from whether the final answer matches a reference answer, not from a teacher showing which searches to make. [S1] [S2] [S3]

## What

Search-R1 trains the **model that calls the search engine**, not the search engine itself. Unlike the paper’s one-shot retrieval baseline, which searches with the original question before generating, Search-R1 can use the result of one search to decide what to search for next, or answer without searching. Unlike a prompting-only loop, the model practices these decisions during training. [S1] [S3] [S4]

The training inputs are questions paired with short reference answers, a starting language model, and access to a retriever (the component that finds passages). The output is a tuned model that can produce a short answer using the same search interface. The reference answer is used for scoring, not supplied to the model as evidence. In the main experiments the retriever is E5, which ranks passages by similarity to the query, and the collection is a 2018 snapshot of Wikipedia, not the live web. [S2] [S3] [S4]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| One-shot retrieval-augmented generation (RAG) | The paper’s baseline retrieves passages once for the original question and gives them to the model before it answers. [S1] [S4] | A broad initial search may not surface a fact whose relevance becomes clear only after reading an earlier result. |
| Multi-hop question answering | Answering a question by combining more than one piece of information. [S4] [S6] | A model can turn a missing piece into a follow-up query; multiple calls alone do not prove that the model combined the evidence correctly. |
| Rollout | One recorded attempt: model-written reasoning and queries, inserted search results, and any final answer. [S2] [S3] | The model sees the whole history, but did not generate every part of it. |
| Retrieved-token loss masking | Excluding the search engine’s text from the model’s token-level training objective while leaving that text visible in the history. Tokens are pieces of text. [S2] | The model can learn to act on a passage without getting credit or blame for writing the passage itself. |
| Exact match (EM) | A check that scores whether the extracted final answer matches the reference answer. [S3] [S4] | The check supplies a cheap training signal and an evaluation metric, but does not check the evidence or reasoning. |

## Why

**Why solve this problem?** A language model does not necessarily remember the facts needed for an answer. One search made before reasoning can help, but the useful next query may depend on a name, date, or other fact discovered only after reading the first results. [S1]

**What did prior work do?** Lewis et al.’s RAG is the basis for the paper’s retrieve-then-answer comparison. IRCoT and ReAct already interleave reasoning and retrieval using prompts; they do not train a search strategy through feedback from final answers. DeepSeek-R1-style training learns from outcome feedback; the paper’s R1 comparison applies that approach on the same question data but without a search engine. [S1] [S4]

**What does this paper do differently, and why?** Search-R1 uses reinforcement learning: it samples answer attempts with the retriever in the loop, scores the outcomes, and adjusts the model so that choices associated with better outcomes become more likely. A useful follow-up query can therefore be reinforced even if no human labeled it as the right query. The trade-off is that the reward does not say which choice helped, and a correct guess can earn the same reward as an answer fully supported by the passages. [S2] [S3] [S6]

## When

A team building a question-answering assistant over a document collection can use Search-R1 as a recipe to test whether learned follow-up searches help with questions whose answers are spread across documents. In the paper, the authors train on Natural Questions (NQ) and HotpotQA, then evaluate on held-out splits of those two datasets and five others: TriviaQA, PopQA, 2WikiMultiHopQA, MuSiQue, and Bamboogle. They compare Qwen2.5 models trained with Search-R1 against one-shot RAG, prompted multi-step search (IRCoT and Search-o1), reasoning-only RL (R1), and other baselines. Retrieval-based comparisons use the same retriever and collection, with three passages per search by default; several calls can still give a model more total passages than one call. [S4]

On Table 2’s seven-dataset average, **Qwen2.5-7B Search-R1-base scored 43.1% exact match**, versus 34.8% for rejection sampling, 30.4% for one-shot RAG, and 27.6% for R1-base without retrieval. The best 3B Search-R1 row scored 32.5% versus 27.0% for the 3B RAG baseline. Average gains do not imply a win on every dataset: on 3B Bamboogle, prompted Search-o1 scored 32.0% while Search-R1-instruct scored 26.4%. [S4]

Those scores measure agreement with short reference answers, not whether the model found trustworthy support or gave a useful citation. The paper shows a case where irrelevant passages misled the model. **Deployment implication:** test evidence support, coverage of your collection, and the cost of repeated searches separately. Because the main experiments use a fixed Wikipedia snapshot, they do not establish that the approach answers current questions accurately on the live web. [S3] [S4] [S6]

## How

[Figure 1 in the paper](https://arxiv.org/pdf/2503.09516v5#page=4) places the search engine inside the rollout (answer-attempt) loop for both training methods. Follow the connection between the policy model—the model making the decisions—and the search engine before looking at how the completed attempt is scored. [S2]

1. **Start from the question.** A prompt tells the model to write its reasoning inside `<think>` tags, ask for a lookup with `<search>…</search>`, or give a short final answer with `<answer>…</answer>`. The prompt establishes the format without supplying a search plan for each question. [S3]
2. **Hand off a search and resume.** When the model emits a complete search request, the surrounding program extracts the query, fetches passages, and inserts them into the attempt inside `<information>…</information>` tags. The model continues from that history and can ask another question, reformulate the search, or answer. A valid final answer ends the loop; a fixed action budget bounds it (four actions in the main setup). The algorithm also uses an action for a retry when it cannot parse a search or answer. [S3] [S4]
3. **Score the outcome.** The trainer extracts the final answer and checks it against the reference. The paper does not award separate points for searching, formatting the response, or taking a particular reasoning path. PPO is the default update method and uses a learned estimate of expected reward; GRPO instead compares the rewards of several attempts at the same question. Both use the same kind of search interaction. [S2] [S3] [S4]
4. **Update the model, not the tool.** The trainer keeps search passages in context so the model can learn to respond to them, but masks them out of the token-level policy update. The objective evaluates model-written choices, including the query and the answer, rather than treating copied-in observations as actions the model took. At inference, the model still reads the retrieved passages, but no reference answer or training update is needed. [S2] [S3]

## Worked Example

**Paper example:** Table 18 asks which of two baseball figures, Jed Hoyer or John William Henry II, is older. The trained model first searches for the two names together. The shown Hoyer passage describes his career but does not give a birth date. The model then searches for Henry by name and gets a passage giving his birth year as 1949. Finally, it searches specifically for Hoyer’s birth year. [S6]

The model says Hoyer was born in 1973 and returns `<answer>John William Henry II</answer>`. Given the two stated years, 1949 comes before 1973, so Henry is older. The final string matches the reference answer and passes the exact-match check. But the displayed passage for the third search repeats the earlier Hoyer excerpt without showing the 1973 date. The trace shows the model reformulating a query and getting the final answer right; it does **not** show where the model obtained Hoyer’s birth year. A grounded-answer check would still need a passage supporting that date. [S3] [S6]

## Differentiators

- **Mask the loss, not the context.** In Table 4’s Qwen2.5-7B-base PPO comparison, mean exact match increased from **34.3% without masking** to **43.1% with masking**, and all seven dataset scores increased. This comparison tests whether to train on retrieved text as though the model generated it; both variants can see the retrieved passages. [S2] [S5]
- **Learn from sampled attempts rather than only copying successes.** The rejection-sampling baseline generates five candidate responses per training question and fine-tunes on correct attempts using the same multi-turn search mechanism. Search-R1 instead performs RL updates using rewards from the attempts it generates while training. This makes rejection sampling a closer comparison than one-shot retrieval. [S4]
- **State the baseline when quoting gains.** The pinned PDF reports a 24% relative gain for 7B. Table 2 gives about 24% relative to rejection sampling (43.1% versus 34.8%), the strongest comparison by average score, and about 42% relative to one-shot RAG (43.1% versus 30.4%). The size of the gain depends on which method you compare against. [S4]

## Relationships

[Understanding Tool-Integrated Reasoning](arxiv-2508.19201.md) also studies models that alternate reasoning with tool use. Search-R1’s search engine returns existing passages for factual answers; the other paper’s Python interpreter computes results for math problems. Search-R1 uses final-answer feedback to learn search behavior, whereas the other paper additionally tests a training adjustment that favors earlier code calls among attempts that answer correctly. [S2] [S3]

## Technical Depth

### Algorithm 1: the multi-turn search loop

[Algorithm 1 (p. 6)](https://arxiv.org/pdf/2503.09516v5#page=6) takes the prompted question, the language model, a search engine, and a budget of model actions. It returns the **whole attempt**, not just the answer: model-written text plus whatever results or retry cues the surrounding program inserted. The pseudocode below restates the paper’s control flow. [S3]

```python
def collect_attempt(question, model, search, action_budget):
    history = ""
    for _ in range(action_budget):
        turn = generate_until(
            model, question, history, stop=("</search>", "</answer>", "<eos>")
        )
        history += turn

        query = tagged_text(turn, "search")
        if query is not None:
            history += "<information>" + search(query) + "</information>"
        elif tagged_text(turn, "answer") is not None:
            break
        else:
            history += retry_cue

    return history
```

`generate_until` generates one token at a time, using the question, prior history, and the text already written in the current turn. It stops at a closing search tag, a closing answer tag, or the end-of-sequence marker (`<eos>`). `tagged_text` reads only the new turn and requires both tags. That keeps previously inserted passages or earlier requests from being interpreted as fresh actions. An end-of-sequence marker alone does not count as a final answer: if no complete search or answer block appears, the program adds a cue asking the model to try again. [S3]

In the paper’s four-action setup, a search followed by a malformed turn uses two actions even though only one search ran. If the third action gives a complete answer, the loop stops without spending the fourth. If no complete answer appears before the budget runs out, the loop still returns the accumulated history; that return does not guarantee an answer was produced. [S3] [S4]

## Source Locators

- S1: §1–2, pp. 1–3 (motivation and prior work)
- S2: §3.1, pp. 3–5; Figure 1, p. 4; Appendix A, p. 15 (training objective and masking)
- S3: §3.2–3.4, pp. 5–6; Table 1, Algorithm 1, and Eq. 4 (search loop, prompt, and reward)
- S4: Abstract, p. 1; §4.1–4.4, pp. 6–8; Table 2, p. 8; Appendix B, pp. 15–16 (setup and main results)
- S5: §5.1–5.4, pp. 8–9; Tables 3–4; §6, p. 10 (training comparisons and scope)
- S6: Appendix J, Tables 18 and 20, pp. 29 and 31 (query retry and misleading retrieval)

## FAQ

### Why is the main figure linked rather than embedded?

[Figure 1 (p. 4)](https://arxiv.org/pdf/2503.09516v5#page=4) is the paper’s overview of how the model calls the search engine during training. The [pinned arXiv record](https://arxiv.org/abs/2503.09516v5) lists a [non-exclusive license to distribute](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). That license lets arXiv distribute the paper but does not itself grant this wiki permission to reproduce the figure. The **How** section links directly to the figure and explains what to look for. [S2]
