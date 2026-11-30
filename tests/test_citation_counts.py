import unittest
from harness import citation_counts
from harness.check_wikilint import PAPERS


class FixtureOpenAlex:
    def resolve(self, value):
        if value == "https://arxiv.org/pdf/2401.00001v1":
            return {"id": "https://openalex.org/W1", "cited_by_count": 1234}
        raise ValueError("no matching OpenAlex work")

    def get(self, *, filter, **params):
        return {"results": [{"display_name": "Venue: Paper", "cited_by_count": 7},
                            {"display_name": "Missing, extended", "cited_by_count": 99}]}


PAGES = [
    (PAPERS / "a.md", {"id": "arxiv-2401.00001", "title": "Known", "source": {"url": "https://arxiv.org/pdf/2401.00001v1"}}),
    (PAPERS / "b.md", {"id": "arxiv-2401.00002", "title": "Missing", "source": {"url": "https://arxiv.org/pdf/2401.00002v1"}}),
    (PAPERS / "c.md", {"id": "conference-venue-1", "title": "Venue: Paper", "source": {"url": "https://example.org/paper"}}),
]
INDEX = """# Research wiki

- [Known](papers/2024/arxiv-2401.00001.md) — Summary. · Cited by 5 (OpenAlex, 2020-01-01)
  - [Algorithm walkthrough](papers/2024/arxiv-2401.00001_algorithm.md)
- [Missing](papers/2024/arxiv-2401.00002.md) — Other summary.
- [Venue: Paper](papers/2024/conference-venue-1.md) — Venue summary.
"""


class CitationCountTests(unittest.TestCase):
    def test_replaces_stale_count_and_marks_unresolved(self):
        updated = citation_counts.update_index(INDEX, FixtureOpenAlex(), PAGES, today="2026-11-30")
        self.assertIn("— Summary. · Cited by 1,234 (OpenAlex, 2026-11-30)\n", updated)
        self.assertIn("— Other summary. · Cited by: not found in OpenAlex (2026-11-30)\n", updated)
        self.assertIn("— Venue summary. · Cited by 7 (OpenAlex, 2026-11-30)\n", updated)
        self.assertIn("  - [Algorithm walkthrough](papers/2024/arxiv-2401.00001_algorithm.md)\n", updated)
        self.assertEqual(updated, citation_counts.update_index(updated, FixtureOpenAlex(), PAGES, today="2026-11-30"))

    def test_updates_only_requested_ids(self):
        updated = citation_counts.update_index(INDEX, FixtureOpenAlex(), PAGES, {"arxiv-2401.00002"}, "2026-11-30")
        self.assertIn("· Cited by 5 (OpenAlex, 2020-01-01)", updated)
        self.assertIn("· Cited by: not found in OpenAlex (2026-11-30)", updated)


if __name__ == "__main__":
    unittest.main()
