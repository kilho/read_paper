---
schema_version: 4
id: arxiv-2506.07982
title: "τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment"
year: 2025
authors: [Victor Barres, Honghua Dong, Soham Ray, Xujie Si, Karthik Narasimhan]
topics: []
source:
  version: v1
  url: https://arxiv.org/pdf/2506.07982v1
sources:
  S1: "§1–2 (motivation and comparison with τ-bench), pp. 1–4; Figure 1"
  S2: "§3.1 (dual-control formalism), pp. 4–5; Figures 1–2"
  S3: "§3.2–3.3 (task generation and evaluation), pp. 5–6; Table 1; Appendix A, Tables 3–4, p. 14"
  S4: "§4.1–4.2 (setup, results, and ablations), pp. 6–9; Figures 3–6"
  S5: "§4.3 (simulator audit), pp. 9–10; Table 2; §5 (limitations), p. 11; Appendix E.3–E.4, p. 47"
  S6: "Appendix A.2–A.4 (example task and Default/No-User trajectories), pp. 15–20"
  S7: "Appendix B (benchmark verification), p. 20; Appendix C.1–C.2 (agent and user prompts), pp. 21–22"
relationships:
  - paper: arxiv-2406.12045
    type: extends
    reason: "Extends τ-bench with a telecom domain where the simulated user has tools, programmatically composed tasks, and ablations of shared control."
---

# τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment

## Overview

τ²-bench tests whether a customer-support agent can solve a problem when **the customer must carry out some of the actions**. Unlike τ-bench, where only the support agent can use tools, the new telecom domain gives the simulated customer tools for operating a mock phone. The agent must coordinate account-side actions with customer-guided phone repairs, not simply fix everything itself. [S1] [S2]

## What

This is a benchmark, not a support-agent algorithm. The agent receives a policy and account-management tools; another language model plays a customer with private scenario instructions and, in telecom, tools for checking and changing a simulated phone. Telecom success is checked against the final environment state, not the customer's claim that the phone works. [S2] [S3] [S7]

The benchmark retains retail and airline tasks from τ-bench and adds **114 evaluated telecom tasks**, sampled from **2,285 generated tasks** covering cellular service, mobile data, and multimedia messaging. **Only telecom introduces user-side tools** in this paper: retail and airline remain single-control domains. [S3]

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Single-control vs. dual-control | Only the support agent can act through tools vs. both the agent and simulated customer having their own tools. [S1] [S2] | A phone setting may require a clear instruction to the customer, not an agent-side API call. |
| Decentralized partially observable decision process (Dec-POMDP) | Participants have different actions and observations of a shared changing world. [S2] | The customer must communicate phone observations the agent cannot directly see. |
| Atomic subtask | One issue defined by initialization calls, solution calls, and final-state checks. [S3] | Combining issues creates tasks whose known solution can be checked programmatically. |
| Assertion | A programmed condition such as whether the phone has cellular service. [S3] | The scorer checks the resulting state, not just reassuring conversation. |
| pass^k | The chance that all of k independent attempts at a task succeed, averaged across tasks; inherited from τ-bench. [S1] [S4] | Unlike pass@k, it measures consistency rather than whether at least one retry works. |

## Why

**Why solve this problem?** Technical support often depends on actions only the customer can perform, such as turning off airplane mode or reinserting a SIM card. Correct internal tool use is insufficient if the agent cannot guide the customer through the remaining steps. [S1]

**What did prior work do?** τ-bench combined a simulated customer, policies, and agent tools in retail and airline workflows. The customer supplied goals, preferences, and confirmations but could not inspect or change the environment through tools. That tests conversation and policy-constrained actions, but not coordinating two participants who can both change the world. [S1]

**What does this paper do differently, and why?** A tool-backed phone grounds customer reports in observations; composing small, verified issues controls task complexity. The trade-off is a curated simulation: the customer follows agent requests rather than independently solving the problem, and new domains still require substantial expert design. [S1] [S3] [S5] [S7]

## When

A technical-support team can test whether its assistant combines account lookups with customer-guided troubleshooting, then compare variants with direct tool access or a supplied solution plan. A pass establishes the programmed success conditions, **not an ability to teach real novices**: the authors explicitly acknowledge that the benchmark does not model the expert–novice understanding gap, despite persona prompts. [S3] [S4] [S5]

The paper evaluates GPT-4.1, GPT-4.1-mini, o4-mini, and Claude 3.7 Sonnet, with a GPT-4.1 customer simulator and four runs per task at temperature 0. Figure 4's original-policy telecom results show GPT-4.1 at **34% Default vs. 52% No-User**, and o4-mini at **42% vs. 67%**: gaps of **18 and 25 percentage points**, not relative percentages. **Interpretation:** No-User also supplies a problem ticket and success criteria, so the gap does not measure communication errors alone. These are 2025 results, not current rankings. [S4]

## How

![Paper overview showing separate policy and scenario instructions, agent and customer tools, and connected account-side and phone-side databases.](arxiv-2506.07982.png)

*Cropped from [Figure 1, p. 2](https://arxiv.org/pdf/2506.07982v1#page=2), Barres et al., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Notice the separate tool access: the customer can change the phone, while the support agent works with account-side data. Paper caption: “Supporting dual-control environment in τ²-bench. The agent have access to a set of tools that interact with a database, and is tasked with resolving the user’s request via Tool-Agent-User (TAU) interactions while adhering to the domain policy. To test real-world scenarios, the user is simulated by another AI agent given a scenario-based instruction and a set of tools that interact with its own database. The simulated user can be regarded as handling an easier version of the TAU interaction in a dual format (Tool-User-Agent), where it only need to follow instructions but does not need to reason about solutions for the task.” [S2]*

1. **Construct a task.** Define issues with setup, solution, and assertion functions. Select at most one issue per subtask group, then verify that applying the combined solution satisfies the assertions. Sample tasks across intents and subtask counts. [S3]
2. **Split capabilities.** Give the agent the policy and account tools, and the customer its scenario and phone tools. The customer must use tools only when asked and ground reports in their results; private tool-call messages are not shown to the agent. [S2] [S7]
3. **Alternate messages and actions.** Each participant sends a message or calls a tool. The agent asks for phone observations, diagnoses the issue from replies, then requests phone changes or makes account changes itself. [S2] [S7]
4. **Check and repeat.** Telecom assertions determine success. Four runs per task support pass^1 through pass^4; higher k requires success on every attempt, not the best attempt. [S1] [S3] [S4]

## Worked Example

**Paper example:** Appendix A.2–A.3 combines two faults: airplane mode is on and the SIM card is unseated. The customer initially reports “No Service”; the support agent is not handed the hidden fault list. [S6]

| Step | What the agent and customer do | Result in the paper's trajectory |
| --- | --- | --- |
| Identify and inspect | After identifying the account, the agent asks about connectivity. The customer calls `get_network_status()` and reports airplane mode is on and no signal is shown. | The private tool result also identifies an invalid SIM; the agent must work from what the customer communicates. |
| Try the first repair | The agent asks the customer to turn airplane mode off; the customer calls `toggle_airplane_mode()`. | Airplane mode is now off, but the phone still shows “No Signal.” Fixing one issue is not enough. |
| Diagnose the remaining issue | The agent asks about SIM status; the customer calls `get_sim_status()` and reports that the SIM is invalid or unrecognized. | The agent now has an actionable report of the remaining fault. |
| Finish and verify | The agent asks the customer to remove and reinsert the SIM; the customer calls `reseat_sim_card()`. | The tool returns excellent 5G signal. The task's `assert_service_status(expected_status="connected")` condition is satisfied. |

The task succeeds because service is restored in the simulated state, not merely because the customer says “thank you.” Ending after turning airplane mode off would leave the connection assertion false. In Appendix A.4's No-User version, the agent calls the same phone tools directly; that removes the need to elicit observations and guide customer actions. [S3] [S6]

## Differentiators

### Specifically versus τ-bench

| Dimension | τ-bench | What τ²-bench changes |
| --- | --- | --- |
| Who can act | Only the support agent has tools; the customer communicates. | The new telecom customer's separate phone tools make coordination necessary. Retail and airline are not converted to dual control. [S1] [S3] |
| Customer knowledge | Scenario instructions describe relevant goals, preferences, and facts. | Telecom reports can be grounded in actual phone-tool observations, rather than inferred from scenario text alone. [S1] [S7] |
| Task construction | The predecessor used manually curated scenarios. | Telecom composes atomic issues with setup, solution, and assertion functions, enabling controlled combinations and automatic solution checks. This verifies the modeled tasks, not completeness over real telecom problems. [S1] [S3] |
| Success criteria | Database matching and required communicated information. | The framework adds status assertions and other optional criteria; **telecom uses environment assertions only**, not a requirement to reproduce the reference tool-call sequence. [S3] |
| Failure diagnosis | Cannot directly test customer-side tool coordination. | No-User gives the agent all tools; Oracle Plan gives a reference solution sequence while retaining the customer. These probe different burdens, not perfectly separable error classes. [S4] |
| Reliability metric | pass^k measures success on all k attempts. | The metric is retained, not newly introduced; the interaction model is the main change. [S1] [S4] |

**A more constrained simulator is not an error-free simulator.** In the authors' manual audit, telecom had errors in 8/50 conversations, including 3/50 task-critical errors, versus 20/50 and 47/100 total errors in retail and airline. The domains differ, so these counts do not isolate the causal effect of user tools. Table 2's caption says there were no critical telecom errors, but its numerical row, §4.3, and Appendix E report otherwise; the counts here follow those consistent sources. [S5]

## Relationships

Extends [τ-bench](../2024/arxiv-2406.12045.md): keeps policy-constrained tool-and-conversation evaluation and pass^k, but adds the tool-using telecom customer, compositional tasks, and shared-control diagnostics. [S1] [S3] [S4]

## Source Locators

- S1: §1–2 (motivation and comparison with τ-bench), pp. 1–4; Figure 1
- S2: §3.1 (dual-control formalism), pp. 4–5; Figures 1–2
- S3: §3.2–3.3 (task generation and evaluation), pp. 5–6; Table 1; Appendix A, Tables 3–4, p. 14
- S4: §4.1–4.2 (setup, results, and ablations), pp. 6–9; Figures 3–6
- S5: §4.3 (simulator audit), pp. 9–10; Table 2; §5 (limitations), p. 11; Appendix E.3–E.4, p. 47
- S6: Appendix A.2–A.4 (example task and Default/No-User trajectories), pp. 15–20
- S7: Appendix B (benchmark verification), p. 20; Appendix C.1–C.2 (agent and user prompts), pp. 21–22

## FAQ
