---
schema_version: 4
id: arxiv-2412.05467
title: "The BrowserGym Ecosystem for Web Agent Research"
year: 2024
authors: [Thibault Le Sellier De Chezelles, Maxime Gasse, Alexandre Lacoste, Alexandre Drouin, Massimo Caccia, Léo Boisvert, Megh Thakkar, Tom Marty, Rim Assouel, Sahar Omidi Shayegan, Lawrence Keunho Jang, Xing Han Lù, Ori Yoran, Dehan Kong, Frank F. Xu, Siva Reddy, Quentin Cappart, Graham Neubig, Ruslan Salakhutdinov, Nicolas Chapados]
topics: []
source:
  version: v4
  url: https://arxiv.org/pdf/2412.05467v4
sources:
  S1: "§1 (Introduction), pp. 1–3; Figure 1"
  S2: "§3 (BrowserGym), pp. 4–8; Figures 2–7"
  S3: "§4 (Unification of Web Agent Benchmarks), pp. 8–10; Table 1 and Figure 8"
  S4: "§5 (AgentLab), pp. 10–14; Figure 9"
  S5: "§6 (Experiments), pp. 14–17; Table 2 and Appendix E, Table 5"
  S6: "§7.1 (Limitations), pp. 17–18"
relationships:
  - paper: arxiv-2403.07718
    type: evaluates
    reason: "Runs agents on WorkArena L1, L2, and L3 as part of its cross-benchmark comparison."
---

# The BrowserGym Ecosystem for Web Agent Research

## Overview

BrowserGym and AgentLab make it easier to build and compare agents that use a browser to complete tasks. BrowserGym gives different web benchmarks a shared task interface; AgentLab helps configure agents, run experiments, save traces, and inspect results. This is a research framework, not a ready-to-use consumer assistant, and a shared interface does not make different benchmark scores interchangeable. [S1] [S2] [S4]

## What

The paper presents two connected tools: BrowserGym exposes browser tasks through a common observation-and-action interface, while AgentLab supplies reusable agent components and experiment management. The authors connect six benchmark families—including MiniWoB, WebArena, WorkArena, and AssistantBench—and use one agent framework to compare six model configurations across them. Each benchmark still has its own tasks, environment, and evaluation scope; the common interface makes the same agent easier to run across them, not the tasks identical. [S1] [S3] [S5]

![Original summary of AgentLab running agents through BrowserGym's shared interface over several web benchmark families.](arxiv-2412.05467.svg)

*Original summary of the framework described in Figure 1 and Sections 3–5: AgentLab organizes agent experiments, BrowserGym standardizes the task interaction, and benchmark adapters provide the tasks. The figure is a summary, not a reproduction of the paper's figure. [S1] [S2] [S3] [S4]*

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| Web agent | A program that follows a user's instruction by observing and acting on a website's user interface. [S1] | The paper evaluates actions through the browser UI, rather than requiring a site-specific API. |
| Observation and action space | The information an environment gives an agent and the actions the agent is allowed to send back. [S2] | BrowserGym's shared interface lets an agent implementation be reused across compatible benchmarks. |
| DOM and accessibility tree | Structured descriptions of page elements: the DOM reflects page structure, while the accessibility tree describes elements in terms assistive technologies use. [S2] | Agents can use these text-like descriptions instead of relying only on screenshots. |
| BrowserGym ID (`bid`) | A unique identifier added to each page element so an agent can refer to a particular element. [S2] | It helps turn an observation such as “click the Submit button” into an unambiguous browser action. |
| Study | AgentLab's saved configuration for experiments across agents on a benchmark. [S4] | It organizes runs, parallel work, and records used to understand or reproduce an evaluation. |

## Why

**Why solve this problem?** Web-agent benchmarks had grown quickly, but each often came with separate code and evaluation procedures. Re-implementing agents for each benchmark makes comparisons cumbersome, while inconsistent setups make it harder to tell whether a score difference reflects an agent or an evaluation setup. [S1]

**What did prior work do?** Existing benchmarks such as MiniWoB, WebArena, and AssistantBench test different kinds of browser work, from controlled interactions to open-web information searches, but their separate implementations and formats create research silos. Drouin et al. (2024) had introduced BrowserGym as a gym-like interface for web tasks; the present paper builds on that library rather than proposing the first shared web-agent environment. [S1] [S2] [S3]

**What does this paper do differently, and why?** It expands BrowserGym to expose multiple existing benchmarks through one environment interface, and adds AgentLab's reusable agent and study tooling. The shared interface reduces adaptation work and makes cross-benchmark experiments more practical, while benchmark-specific settings, task definitions, backends, and resets remain necessary. [S1] [S2] [S3] [S4]

## When

Researchers developing a browser agent can use BrowserGym to test the same implementation on tasks from several benchmark families, then use AgentLab to run configured studies and inspect traces when the agent fails. A score verifies task success under that benchmark's task set, agent configuration, and environment; it does not establish that the agent is safe on the open web, works for every website, or will repeat the result under changing websites or model services. Compare results with attention to the paper's setup: VisualWebArena was run only with models supporting multimodal input, and WorkArena L3 results for all models except Claude 3.5 Sonnet were taken from prior work rather than newly run in this experiment. [S5] [S6]

## How

1. **Create a task environment.** A BrowserGym task sets up a browser state and returns a user goal. A task's `validate()` logic checks the page and conversation after actions, then reports reward and whether the task has ended. [S2]
2. **Give the agent observations.** The environment can expose the goal or chat, open tabs, page structure such as the DOM and accessibility tree, element identifiers and screen coordinates, a screenshot, and any previous-action error. The agent implementation decides how to select and format these pieces for its model. [S2]
3. **Execute an action.** The basic action can be Python code that drives Playwright; a configurable action mapping can restrict or transform what the agent submits. BrowserGym's default high-level action set provides predefined browser operations. [S2]
4. **Reuse the agent across benchmarks.** Each supported benchmark is exposed through the common API, with its own recommended action set, seed count, step limit, and backend preparation where needed. [S3]
5. **Run and inspect experiments.** AgentLab's Study organizes runs and can use multiple processes; AgentXRay displays prompts, observations, actions, and traces. Study records package and benchmark details to support reproducibility, although these records cannot freeze a live website or a changing hosted model. [S4] [S6]

## Worked Example

**Illustrative example:** Suppose a MiniWoB task asks an agent to select a requested option from a web form. BrowserGym sets up the page and supplies the goal; the agent sees a page observation with identifiable elements, chooses a click action for the matching option, and BrowserGym executes it. The task validator then checks the resulting page state and returns a reward or completion signal. The example explains the interaction loop, not a specific task instance or a result reported by the paper. A correct action in this one controlled form would not show that the same agent can handle an open-web search or a multi-page enterprise workflow. [S2] [S3]

## Differentiators

- **A common interface, not a common benchmark:** MiniWoB, WebArena, WorkArena, WebLINX, VisualWebArena, and AssistantBench retain their distinct tasks, backends, step budgets, and evaluation settings. [S3]
- **Research tooling, not only task wrappers:** AgentLab adds experiment management, parallel execution, trace inspection, agent-building components, and records for reproducibility. [S4]
- **Flexible actions, with a trade-off:** Raw executable Python makes the action space powerful, but the authors warn that it can expose users to vulnerabilities and safety risks. An action mapping can constrain inputs, but the framework's existence alone is not a safety guarantee. [S2] [S6]

## Evidence

In the paper's experiments, Claude 3.5 Sonnet reached **39.1% ± 3.2%** task success on WorkArena L2, compared with **8.5% ± 1.8%** for GPT-4o. GPT-4o led on VisualWebArena at **26.7% ± 1.5%**, compared with Claude 3.5 Sonnet's **21.0% ± 1.3%**. The table covers six benchmark families, with WorkArena reported at three levels, and uses the paper's GenericAgent configuration; these are results for the model checkpoints and benchmark setup available to the authors, not current model rankings. [S5]

## Relationships

The paper evaluates the WorkArena benchmark at three levels, described in [WorkArena](arxiv-2403.07718.md). [S3] [S5]

## Source Locators

- S1: §1 (Introduction), pp. 1–3; Figure 1
- S2: §3 (BrowserGym), pp. 4–8; Figures 2–7
- S3: §4 (Unification of Web Agent Benchmarks), pp. 8–10; Table 1 and Figure 8
- S4: §5 (AgentLab), pp. 10–14; Figure 9
- S5: §6 (Experiments), pp. 14–17; Table 2 and Appendix E, Table 5
- S6: §7.1 (Limitations), pp. 17–18

## FAQ
