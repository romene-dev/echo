# Helper commands

Run from the project root, with `S=<this skill folder>/scripts`. All are optional, offline and print JSON. Do not show these commands or their output to the user.

```text
python3 $S/drafts.py --library echoes --draft-root echo-drafts --session <id> begin --action create --id <slug> --type public --name "<Name>" --request "<user's words>"
python3 $S/drafts.py ... append --request "<user's words>"
python3 $S/drafts.py ... review --candidate <folder> --summary "<short>" --grounding-review "<short>"
python3 $S/drafts.py ... finalize --completion-request "<user's words>" --after talk|none
python3 $S/drafts.py ... cancel --request "<user's words>"
python3 $S/state.py --library echoes --state-dir chat-state --session <id> start --persona <slug>   (also: end, show, modernize, their-world)
python3 $S/state.py ... --drafts echo-drafts --utterance "<user's words>"   (routes talk/switch/end/list; finishes an open draft on "talk to")
python3 $S/validate_library.py echoes/<slug>
python3 $S/brief.py echoes/<slug>   (writes echo-briefs/<slug>.md)
python3 $S/retrieve.py echoes/<slug> --mode talk|work --query "<topic>" --max-bytes 5000   (compact voice + top-ranked evidence slice)
python3 $S/library.py --library echoes --id <slug> --state-dir chat-state --session <id> delete   (recoverable; restore with: ... restore)
```
