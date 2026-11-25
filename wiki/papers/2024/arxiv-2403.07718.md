---
schema_version: 4
id: arxiv-2403.07718
title: "WorkArena: How Capable Are Web Agents at Solving Common Knowledge Work Tasks?"
year: 2024
authors:
  - Alexandre Drouin
  - Maxime Gasse
  - Massimo Caccia
  - Issam H. Laradji
  - Manuel Del Verme
  - Tom Marty
  - Léo Boisvert
  - Megh Thakkar
  - Quentin Cappart
  - David Vazquez
  - Nicolas Chapados
  - Alexandre Lacoste
topics: []
source:
  version: v5
  url: https://arxiv.org/pdf/2403.07718v5
sources:
  S1: "§1 (Introduction) and §2 (Related Works), pp. 1–3; Figure 1"
  S2: "§3.1–3.3 (tasks, challenges, and availability), pp. 3–5; Figures 2–3; Table 6"
  S3: "§4–4.2 (BrowserGym and its capabilities), pp. 5–6; Figure 1; Table 10"
  S4: "§5.1–5.4 (agent design, protocol, results, and ablations), pp. 6–9; Tables 1–5; Figure 4"
  S5: "§6 (Conclusion) and Impact Statement, pp. 9–10"
relationships:
  - paper: arxiv-2404.07972
    type: contrasts_with
    reason: "Both benchmark interactive computer agents, but WorkArena targets enterprise web workflows in ServiceNow while OSWorld tests tasks across desktop applications and operating systems."
---

# WorkArena: How Capable Are Web Agents at Solving Common Knowledge Work Tasks?

## Overview

WorkArena tests whether web agents can complete everyday enterprise-software tasks, such as creating records, filtering work lists, and ordering equipment. Its 33 tasks provide 19,912 unique instances on ServiceNow; BrowserGym is the accompanying browser environment that gives agents goals, observations, and actions. The paper's experiments show that these tasks remained difficult for the tested language-model agents. [S1] [S2] [S3] [S4]

## What

WorkArena is a benchmark, not an agent or a training method. Each task gives an agent a natural-language goal and a live ServiceNow interface to operate. BrowserGym supplies the interaction environment: it can show page structure, an accessibility tree, screenshots, and chat; agents can act through element-based or coordinate-based controls, or Python/Playwright code. Task-specific validators check whether the requested result was achieved. [S2] [S3]

![WorkArena task categories and the BrowserGym agent-browser interaction.](arxiv-2403.07718.png)

*Paper Figure 1, p. 2, cropped to its two panels. The left panel shows WorkArena's ServiceNow tasks; the right shows BrowserGym exchanging observations and actions between a web agent and a browser. Paper caption: “Overview of contributions: (a) WorkArena is a benchmark of 33 web tasks and 19,912 unique instances that cover common ways of interacting with the ServiceNow Platform, a widely-used enterprise software platform. (b) BrowserGym is a Python environment for designing and evaluating web agents, which includes a rich set of actions and multimodal observations (shown here the HTML contents of the page, its accessibility tree, and the raw pixels after browser rendering).” Reproduced from Drouin et al., *Proceedings of the 41st International Conference on Machine Learning*, PMLR 235 (2024), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); [paper and publication](https://proceedings.mlr.press/v235/drouin24a.html), [source PDF](https://arxiv.org/pdf/2403.07718v5).*

## Terminology

| Term | Meaning in this paper | Why it matters |
| --- | --- | --- |
| WorkArena | A suite of enterprise web tasks on ServiceNow, with many task instances created from task templates. [S2] | It measures whether agents can handle common work flows in a real enterprise platform, rather than only toy pages. |
| BrowserGym | A browser-based environment for defining and evaluating web-agent tasks. [S3] | It lets researchers compare agents using the same observations and action options, and can host benchmarks beyond WorkArena. |
| Accessibility tree (AXTree) | A structured view of page controls and their semantic roles, available alongside the page's DOM and screenshot. [S3] | It can expose useful labels for controls, although the resulting page representation can still be very large. |
| Validator and oracle | A validator checks whether a task goal was met; an oracle is a hand-written Playwright solution that completes the task. [S2] [S3] | The validator scores the agent's outcome, while the oracle helps confirm that a task is feasible and can help maintain it as the platform changes. |

## Why

**Why solve this problem?** Enterprise software supports routine work such as handling requests, updating records, and ordering equipment, but its dense and sometimes non-standard interfaces can make those tasks slow and difficult. Web agents could assist with such work, but their ability to manage realistic enterprise workflows needs to be measured. [S1] [S2]

**What did prior work do?** MiniWoB studies low-level actions on toy web pages, while WebArena covers realistic sites such as e-commerce and forums. Other work studies web interactions or demonstrations across broader collections of sites. The authors identify enterprise software workflows as a comparatively unexplored setting: these interfaces have large pages and unusual controls, and tasks often require several steps. [S1]

**What does WorkArena and BrowserGym do differently, and why?** WorkArena brings tasks such as filtering service lists, completing detailed forms, searching a knowledge base, and ordering catalog items into a ServiceNow environment. BrowserGym unifies rich observations, multiple action styles, and chat-based instructions, and also supports other benchmarks. This makes enterprise task outcomes testable in a shared framework, but benchmark scores remain specific to the included platform and tasks. [S2] [S3]

## When

An agent developer can use WorkArena to compare web agents on realistic ServiceNow tasks, for example creating a correctly filled user record or filtering an incident list. A passing result means the task's validator accepted the outcome; it does not establish that the agent is safe with live company data, follows every desirable interaction practice, or generalizes to other enterprise platforms. The paper's authors separately note security and privacy concerns for deployed UI agents. [S2] [S5]

The benchmark is open-source and runs on real cloud-based ServiceNow Personal Developer Instances; the authors state that it operates independently of proprietary code. However, the reported agent scores come from three tested language models and the task suite in this paper, not from a broad evaluation of all enterprise software or current agents. The experiments also capped each run at 15 steps, which the authors note may be insufficient for some WorkArena tasks unless the agent can take multiple actions per step. [S2] [S4]

## How

1. **Prepare a task:** WorkArena starts from a human-designed task template, fills it with values such as names or field settings, and initializes the corresponding ServiceNow state. Its 33 tasks cover lists, forms, knowledge-base search, service catalogs, dashboards, and menus. [S2]
2. **Give the agent a goal and observations:** BrowserGym presents the task goal in chat and provides observations of the current browser page, including its DOM, accessibility tree, and screenshot. [S3]
3. **Let the agent act:** Depending on the setup, an agent can use element identifiers, screen coordinates, or Python code with Playwright. BrowserGym applies its action and returns an updated observation. [S3]
4. **Check the result:** A task validator checks the relevant result, such as the database record, list state, final location, or answer text. A separate hand-written oracle can automatically complete the task to verify feasibility and support maintenance. [S2] [S3]

## Worked Example

**Derived example:** Figure 2 gives a task asking an agent to create a user named John Smith with the email `john.smith@workarena.com`. It gives the goal, not a recorded agent trajectory. [S2]

1. The task is initialized with the ServiceNow page where the user record can be created, and BrowserGym presents the natural-language goal in its chat.
2. The agent inspects the form, enters the first name, last name, and email, and submits it. These actions illustrate one possible path; the paper does not report a specific run for this example.
3. The form task's validator queries the database for the record created by the agent and checks that its values match the requested ones. A correctly matching record passes; a missing record or incorrect field value does not. This checks the requested outcome, not whether the agent chose the best or safest interaction sequence. [S2]

## Differentiators

- **Enterprise tasks instead of only general web tasks:** WorkArena includes ServiceNow work such as record creation, list filtering, catalog ordering, and dashboard lookup. The authors emphasize complex, dynamic interfaces, non-standard HTML, and pages whose cleaned HTML can still span 40,000–500,000 tokens. [S1] [S2]
- **A reusable interaction environment:** BrowserGym can combine chat, DOM/AXTree/screenshot observations, and different action spaces; it also supports MiniWoB and WebArena. The framework is distinct from WorkArena itself: one is an environment for agent interaction, the other is a task benchmark. [S3]
- **Outcome-based checks:** Validators check task-specific results rather than requiring an agent to copy an exact action sequence. Oracle solutions provide a reference for task feasibility and upkeep, but are hand-coded solutions rather than evidence that an agent can solve the task. [S2] [S3]

## Evidence

In Table 2, the paper reports average WorkArena success rates of **42.7% ± 1.5** for GPT-4o, **41.8% ± 1.7** for the vision-augmented GPT-4o-V, **17.9% ± 1.5** for Llama 3, and **6.1% ± 1.3** for GPT-3.5. All tested models scored **0%** on the six list-filter task types. The authors used 10 seeds per WorkArena task and report stratified-bootstrap standard errors; these results describe the models and setup tested in 2024, not current agent performance. [S4]

## Relationships

[OSWorld](arxiv-2404.07972.md) also benchmarks interactive computer agents, but covers tasks across desktop applications and operating systems. WorkArena focuses on browser-based workflows in the ServiceNow enterprise platform. [S2]

## Source Locators

- S1: §1 (Introduction) and §2 (Related Works), pp. 1–3; Figure 1
- S2: §3.1–3.3 (tasks, challenges, and availability), pp. 3–5; Figures 2–3; Table 6
- S3: §4–4.2 (BrowserGym and its capabilities), pp. 5–6; Figure 1; Table 10
- S4: §5.1–5.4 (agent design, protocol, results, and ablations), pp. 6–9; Tables 1–5; Figure 4
- S5: §6 (Conclusion) and Impact Statement, pp. 9–10

## FAQ
