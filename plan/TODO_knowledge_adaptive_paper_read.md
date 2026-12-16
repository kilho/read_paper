A Skill is a reusable set of instructions that teaches an AI agent how to perform a particular task. In your case, I would build a Knowledge-Adaptive Paper Reader, rather than a conventional paper summarization skill.

The fundamental objective should be:

Maximize the reader's knowledge gain per unit of reading time, while preserving a deep understanding of the paper's contributions.

The AI should understand both what the paper requires the reader to know and what the reader already knows.

1. Overall architecture

I recommend designing the skill around five components.

Component	Responsibility
Reader Knowledge Profile	Maintain the reader's existing knowledge at the concept level.
Paper Knowledge Decomposition	Identify prerequisites, existing techniques, and novel contributions.
Knowledge Gap Analysis	Determine what needs explanation and what can be skipped.
Adaptive Explanation	Allocate explanation depth according to knowledge gaps and importance.
Knowledge Profile Update	Improve future summaries using reader feedback and demonstrated understanding.
2. Maintain a concept-level knowledge profile

I would avoid categorizing a person simply as a beginner, intermediate, or expert in a field. Knowledge is much more granular.

For example, an illustrative reader_profile.yaml:

reinforcement_learning:
  fundamentals: 4
  policy_gradient: 4
  PPO: 3
  GRPO: 3
  DPO: 3
  importance_sampling: 2
  off_policy_correction: 1
  reward_hacking: 3

information_retrieval:
  dense_retrieval: 4
  conversational_search: 4
  contrastive_learning: 4

agentic_memory:
  episodic_memory: 3
  procedural_memory: 3
  memory_consolidation: 2


Define each level using observable capabilities rather than subjective familiarity.

Level	Knowledge	Explanation strategy
0	Unfamiliar	Explain intuition, motivation, and fundamentals.
1	Aware	Explain the mechanism with examples.
2	Working knowledge	Explain technical details and relevant equations.
3	Proficient	Briefly recall relevant mechanisms and focus on differences.
4	Expert	Skip standard explanations; focus on novelty and assumptions.

Keep unknown knowledge separate from level 0. The absence of information does not mean the reader knows nothing.

3. Decompose the paper before summarizing

Before generating a summary, the skill should internally construct a concept dependency graph.

For example, suppose a hypothetical paper proposes a new advantage estimation method for GRPO.

Concept	Reader knowledge	Importance	Action
RL fundamentals	4	Low	Skip
Policy gradient	4	Medium	Skip
GRPO objective	3	High	Brief reminder
Advantage normalization	2	High	Explain selectively
Estimator bias	1	High	Explain thoroughly
Proposed estimator	New	Critical	Deep explanation

The key is that unfamiliar concepts should only be explained if they are necessary to understand the paper. Otherwise, the summary can easily become an unnecessary tutorial.

4. Adapt explanation depth using three factors

I would use the following conceptual prioritization rule:

P(c)=I(c)[α(1−K(c))+βN(c)]P(c)=I(c)\left[\alpha(1-K(c))+\beta N(c)\right]

Where:

I(c)I(c): Importance of concept cc for understanding the paper.
K(c)K(c): Reader's normalized knowledge of the concept.
N(c)N(c): Novelty of the concept relative to prior work.

This is a proposed heuristic, not a validated scoring function. Initially, I would implement it through qualitative instructions rather than numerical computation.

Importantly, even an expert should receive a detailed explanation of the paper's novel contribution.

5. Design the summary for deep and fast reading

I recommend a progressive-depth summary with the following structure.

Section	What to explain	Suggested reading time
1. Core insight	What problem does the paper solve, and what is the key idea?	30 sec
2. Motivation	Why do existing approaches fail?	1 min
3. Knowledge bridge	Only missing prerequisites necessary for understanding.	Adaptive
4. Method	Inputs, outputs, step-by-step mechanisms, equations, and worked examples.	3–5 min
5. Technical novelty	Exactly what changed compared with the closest baseline?	1–2 min
6. Experimental evidence	Main results, ablations, and whether evidence supports the claims.	2 min
7. Critical analysis	Assumptions, limitations, failure cases, and unanswered questions.	1–2 min

Each important claim should reference the original section, equation, figure, or table. The skill should distinguish authors' claims from its own interpretations.

6. Example: Same paper, different readers

Suppose a hypothetical paper proposes removing group-level standard deviation normalization from GRPO.

Reader A: Knows deep learning but not RL

GRPO trains a model by generating multiple responses to the same question and comparing their rewards. Responses that perform better than the group average are encouraged. To understand the proposed modification, we first need to understand how GRPO calculates advantages.

Reader B: Knows RL and PPO but not GRPO

Unlike PPO, which typically uses a learned value function, GRPO estimates relative advantages using rewards from multiple responses to the same prompt. The proposed method modifies how these relative advantages are normalized.

Reader C: Already understands GRPO

The paper removes the group-wise standard deviation from the advantage estimator, changing Ai=(ri−μg)/σgA_i=(r_i-\mu_g)/\sigma_g to Ai=ri−μgA_i=r_i-\mu_g. The key question is how this changes the relative gradient contributions of prompts with different reward variances.

Notice that the difference is not simply the length or technical vocabulary. The starting point of the explanation changes.

7. Recommended skill file structure

I would separate the reusable reading strategy from the personal knowledge state.

adaptive-paper-reader/
├── SKILL.md
├── references/
│   ├── knowledge-levels.md
│   ├── explanation-policy.md
│   ├── summary-template.md
│   └── evaluation-checklist.md
└── assets/
    └── reader-profile-template.yaml

personal-memory/
├── reader-profile.yaml
├── reading-history.jsonl
└── feedback-history.jsonl


Keep personal memory outside the skill itself so that the same skill can be shared across different researchers and updated independently. Persistent updates require a writable memory or storage mechanism.

For your longer-term research wiki, this profile could also be shared with paper recommendation, repository understanding, and technical learning skills.

8. Make it continually improve

I would incorporate a lightweight feedback mechanism.

Reader feedback	Profile adjustment
“I already know this.”	Increase estimated familiarity.
“Explain this equation.”	Identify a possible local knowledge gap.
“Give me an implementation example.”	Adjust explanation preferences, not necessarily expertise.
“Skip the mathematical derivation.”	Update presentation preferences.

Do not automatically assume that reading a summary means the reader has mastered its contents.

My recommendation

Start with a single adaptive-paper-reader skill with three core capabilities:

Concept-level personalization: Understand what the reader already knows.
Dependency-aware explanation: Explain only the missing knowledge necessary to understand the contribution.
Delta-based summarization: Explain new ideas relative to the closest approach the reader already understands.

I would initially use a manually maintained YAML profile and introduce automatic knowledge estimation and feedback-driven updates later.

You can view your Skill library at /skills or ask me to create the skill directly in this conversation.

Would you like me to create the complete SKILL.md and reader-profile.yaml template, designed to be reusable across different AI research fields and different readers?