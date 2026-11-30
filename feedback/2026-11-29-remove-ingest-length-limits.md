# Remove length limits from paper ingestion

- **Affected workflow:** [Ingest a selected paper](../.github/skills/ingest-paper/SKILL.md) and the [paper schema](../schemas/paper.schema.yaml) `why_guidance`.
- **Expected improvement:** Pages generated with `/ingest-paper` were too short and abstract to understand the paper. Remove reading-time and sentence-count targets (such as "five-minute" and "2–3 sentences") and "short" block wording so each section is as long as needed for a first-time reader to understand the paper concretely.
