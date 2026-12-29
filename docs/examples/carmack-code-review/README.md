# Run it yourself: a John Carmack echo reviews a Python file

Everything here runs on your machine. The input file, the sample echo and the checks are all in this repo.

**What a review is.** Echo summarizes what a person has said in public, links each principle to its source, and applies those principles to your work. That is a synthesis of sources by an AI. It is not a verified statement of the person's views, and John Carmack has not seen or endorsed any of this.

## 1. Rebuild the brief (no agent, same output every time)

```bash
git clone https://github.com/romene-dev/echo.git
cd echo
python3 skills/echo/scripts/brief.py samples/john-carmack --out my-brief.md
diff my-brief.md briefs/john-carmack.md && echo identical
```

Every principle in the [sample](../../../samples/john-carmack/philosophy.md) links to its [evidence file](../../../samples/john-carmack/evidences), and the brief lists its sources.

## 2. Run the review (needs Claude Code or Codex)

[Install Echo](../../../README.md#install) in a project, then from the cloned `echo` folder copy the sample and the input file into it:

```bash
mkdir -p /path/to/your/project/echoes
cp -R samples/john-carmack /path/to/your/project/echoes/
cp docs/examples/carmack-code-review/report.py /path/to/your/project/
```

Then ask:

```text
Ask John Carmack to review report.py
```

The wording changes from run to run, because a language model writes it.

## 3. Check the findings (no agent)

```bash
cd docs/examples/carmack-code-review
python3 check_findings.py
```

One of our runs on [report.py](report.py) said this. The last column is what the code really does:

| Finding | Checked |
| --- | --- |
| The cache stores `time.time()`, so a repeat call returns the old timestamp | True |
| Nothing ever evicts cache entries | True |
| Averages divide by every row, even rows missing the field | True |
| Any text field other than `user` raises a `TypeError` | True |
| `ReportBuilderFactory` is "a platform for a requirement nobody has" | Judgement, not a testable claim |
| Empty input divides by zero | **False.** With no rows there are no totals, so the division never runs |

Treat a review as a second pair of eyes, and check a finding before you act on it.
