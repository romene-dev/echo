# Changelog

## Unreleased

- **Reproducible example.** `docs/examples/carmack-code-review/` has the input file, the steps and a script that checks the findings.
- **Correction.** The code review test listed a crash on empty input that does not happen. The results page and the demo now match what the file really does.
- **Codex plugin manifest.** `.codex-plugin/plugin.json` so Echo can be listed and installed as a Codex plugin, plus a square icon and a short privacy note.
- **Private people in the README.** Make an echo of your tech lead or mentor from files you supply; vote for Slack, Notion or Google Docs importers in issue #3.
- **Windows support** (thanks @MOHILMANDAPE15): UTF-8 file handling, portable paths, and CI on Windows.
- **CI hardening.** GitHub Actions pinned to commit SHAs, read-only token, Dependabot for action updates.

## 1.0.0 (2026-11-30)

First public release.

- **Echo.** Build an echo of a great engineer, designer, athlete or founder from their own words, or invent a custom character, then put it to work. Command: `/echo` (or `$echo`, depending on your agent).
- **Work mode.** "Ask [name] to review this", "How would [name] plan this?", "Ask [name] to coach me", and panels of several echoes. Reviews point at exact lines or elements; correctness and your requirements always come first.
- **Briefs.** "[Name]'s principles as a brief" writes their working principles, questions and anti-patterns to `echo-briefs/` for other agents, plans or CLAUDE.md.
- **Working principles.** Every echo stores the rules the person actually works by, linked to dated sources.
- **Natural voice.** Creation researches how the person actually talks from unscripted interviews: answer length, how they assert things, whether they ask questions back, how they handle rivals and criticism. Replies follow that profile instead of a generic assistant voice, with no tacked-on questions, numbered lists in speech or option menus.
- **Evidence first.** Four summary files (philosophy, psychology, emotions, experiences) link to dated, attributed evidence records. Unpopular views are kept as stated; gaps are stated rather than filled.
- **World modes.** Echoes start in their own era. "Modernize" lets them discuss today's world; "return to their world" brings them back.
- **Safe editing.** Creation and updates are drafts you finish explicitly. Ordinary conversation never rewrites a saved echo. Deletion is recoverable.
- **Install anywhere.** One-command plugin install (`/plugin install echo --marketplace romene-dev/echo`), a per-project installer, and skill-installer support.
- **No disclaimers in the way.** Echoes start straight in character; a sincere "are you real?" always gets a truthful answer.
- **Samples.** Two labeled sample echoes in `samples/`, never installed automatically.

### Upgrading from the private `/persona` versions

Rerun the installer with `--replace-legacy`. It backs up the old `persona` skill to `echo-backups/`, installs Echo and keeps using your existing `persona-library/`. Old phrasings ("End persona", "Create an avatar of...") still work. Echoes saved before this release have no speaking-style section; after updating, the agent offers to refresh them, and nothing changes unless you agree.
