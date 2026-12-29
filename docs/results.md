# How well Echo works

We test Echo the way it is used: real echoes, real tasks, separate agent contexts, and a blind judge who does not know which version produced which transcript. Each comparison runs the **same echo files and the same questions** through Echo 1.0 and through an earlier draft of the skill (before the voice method and work mode), so the difference comes from Echo's instructions, not from better research.

Scores are 1 to 5 from an independent judge model. These are small samples meant to catch regressions and show direction, not benchmarks.

## Conversation: does it sound like them?

Echoes of two public figures, eight questions each (opinions, rivals, career, a two-line summary).

| | Earlier draft | Echo 1.0 |
| --- | --- | --- |
| Factual accuracy | 4.5 | **5.0** |
| Voice fidelity | 4.0 | **4.5** |
| Free of assistant habits (closing questions, lists in speech, option menus) | 2.0 | **4.5** |
| Naturalness | 3.0 | **4.5** |

The earlier draft ended answers with coaching questions ("What problem are you working on?"), read out numbered lists, and offered menus mid-character. Echo 1.0 answers the way the person's interviews show they answer, then stops.

## Code review: a programmer's echo reviews a Python file

The file has five real problems: an unused factory, an unbounded global cache, a stale timestamp returned from that cache, wrong averages for missing fields, and a crash on non-numeric fields. The echo was then asked to rewrite the function and plan a performance fix for an 8-second dashboard.

| | Earlier draft | Echo 1.0 |
| --- | --- | --- |
| Real problems caught | 5 of 5 | 5 of 5 |
| Incorrect findings | **0** | 1 |
| Usefulness (specific, actionable, correct) | 5 | 5 |
| Grounding in the person's principles | 5 | 5 |
| Voice fidelity | **5** | 4 |
| Clean experience (no disclaimers in the way, clean endings) | 3 | **5** |

Both found every real problem. Echo 1.0 also said empty input crashes, which it does not. We first counted that as a sixth problem and corrected it on 30 December 2026 after running the file; the judge's scores are from before the correction. [Run the example yourself](examples/carmack-code-review/README.md).

Echo 1.0 adds line numbers, a "fix this one thing first" priority, and a measure-first quarter plan; the earlier draft's prose sounded slightly more like the person.

## Product design: a designer's echo critiques a settings screen

The screen had a promotional countdown banner, 14 ungrouped toggles with redundant options, five icon colours, three button styles, two fonts, and silently discarded changes. The echo then planned an onboarding redesign.

| | Earlier draft | Echo 1.0 |
| --- | --- | --- |
| Usefulness (specific, actionable, correct) | 3 | **5** |
| Grounding in the person's principles | 4 | **5** |
| Voice fidelity | **5** | 4 |
| Clean experience | 3 | **4** |

The earlier draft gave well-voiced general advice. Echo 1.0 gave a ranked, item-by-item fix list with an exact regrouping of the settings, a confirmation step for account deletion, and a step-by-step onboarding plan with permission copy. The judge called it something "a designer could hand straight to a team."

## What the tests changed

Each round of testing fed back into the skill as general rules, never person-specific ones. For example: briefs were rewritten to be agent-first (imperative principles, a review checklist, no evidence clutter) after the judge rated the first version below the earlier draft's; echoes may no longer claim to have run or measured anything a tool did not actually run; and reviews must cover every defect before naming the single highest-leverage fix.

Transcripts from earlier runs are kept in [evaluation/](../evaluation/README.md).
