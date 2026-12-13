import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sp = importlib.util.spec_from_file_location('retrieve', ROOT / 'skills/echo/scripts/retrieve.py')
retrieve = importlib.util.module_from_spec(sp)
sp.loader.exec_module(retrieve)


def make_echo(parent, policy='public', allowed=None):
    root = parent / 'avery'
    (root / 'evidences' / 'work').mkdir(parents=True)
    (root / '.internal').mkdir()
    manifest = {
        'schema_version': 2,
        'id': 'avery',
        'name': 'Avery “Test”',
        'type': 'public',
        'version': 1,
        'source_policy': policy,
        'coverage': 'Synthetic fixture',
        'knowledge': {'default_mode': 'their_world', 'as_of': '2025-06-01', 'cutoff_basis': 'Synthetic'},
    }
    if allowed is not None:
        manifest['allowed_sources'] = allowed
    (root / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False), encoding='utf-8')
    sources = [
        {'id': 's1', 'title': 'Static analysis note', 'locator': 'supplied note 1', 'date': '2025-01-01',
         'retrieved_at': '2026-11-29', 'independence_chain': 'one', 'evidence_path': 'evidences/work/s1.md',
         'author': 'Avery', 'target_attribution': 'Self', 'account_type': 'self_statement', 'context': 'Note'},
        {'id': 's2', 'title': 'Unrelated garden note', 'locator': 'supplied note 2', 'date': '2025-02-01',
         'retrieved_at': '2026-11-29', 'independence_chain': 'two', 'evidence_path': 'evidences/work/s2.md',
         'author': 'Avery', 'target_attribution': 'Self', 'account_type': 'self_statement', 'context': 'Note'},
    ]
    claims = [
        {'id': 'c1', 'text': 'Run automated static analysis on every build to catch bugs early.',
         'subject': 'avery', 'topic': 'testing', 'source_ids': ['s1'], 'locator': 'p1', 'date': '2025-01-01',
         'retrieved_at': '2026-11-29', 'category': 'direct_statement', 'confidence_rationale': 'Synthetic',
         'conflicts': [], 'period': '2025'},
        {'id': 'c2', 'text': 'Watering tomatoes at dawn avoids leaf scorch in summer.',
         'subject': 'avery', 'topic': 'gardening', 'source_ids': ['s2'], 'locator': 'p1', 'date': '2025-02-01',
         'retrieved_at': '2026-11-29', 'category': 'direct_statement', 'confidence_rationale': 'Synthetic',
         'conflicts': [], 'period': '2025'},
    ]
    (root / 'sources.jsonl').write_text('\n'.join(json.dumps(s) for s in sources) + '\n', encoding='utf-8')
    (root / 'claims.jsonl').write_text('\n'.join(json.dumps(c) for c in claims) + '\n', encoding='utf-8')
    (root / 'evidences/work/s1.md').write_text('Static analysis catches null dereferences and type errors before release.\n', encoding='utf-8')
    (root / 'evidences/work/s2.md').write_text('Tomatoes thrive with morning watering and compost.\n', encoding='utf-8')
    (root / 'philosophy.md').write_text(
        '# Philosophy\n\nSummary.\n\n## Working principles\n\n- **Automate bug checks.** How they check it: run static analysis (c1).\n\n'
        '## Questions they ask\n\n- Did static analysis pass?\n\n## What they reject\n\n- Manual-only review.\n',
        encoding='utf-8',
    )
    (root / 'psychology.md').write_text(
        '# Psychology\n\n## How they speak\n\n- Short, direct answers; no closing questions.\n',
        encoding='utf-8',
    )
    (root / 'emotions.md').write_text('# Emotions\n\nUnknown.\n', encoding='utf-8')
    (root / 'experiences.md').write_text('# Experiences\n\n- [s1](evidences/work/s1.md)\n', encoding='utf-8')
    (root / '.internal/changes.md').write_text('Initial.\n', encoding='utf-8')
    return root


class RetrieveTests(unittest.TestCase):
    def test_talk_mode_ranks_relevant_claim_and_keeps_voice(self):
        with tempfile.TemporaryDirectory() as d:
            echo = make_echo(Path(d))
            res = retrieve.build_packet(echo, query='static analysis bugs', mode='talk', max_bytes=4000)
            self.assertEqual(res['claims_included'][0], 'c1')
            self.assertIn('## How they speak', res['packet'])
            self.assertIn('Avery “Test”', res['packet'])
            self.assertLessEqual(res['packet_bytes'], 4000)

    def test_work_mode_includes_principles_and_respects_budget(self):
        with tempfile.TemporaryDirectory() as d:
            echo = make_echo(Path(d))
            res = retrieve.build_packet(echo, query='', mode='work', max_bytes=600)
            self.assertIn('## Working principles', res['packet'])
            self.assertIn('## How they speak', res['packet'])
            self.assertLessEqual(res['packet_bytes'], 600)

    def test_supplied_only_excludes_unlisted_sources(self):
        with tempfile.TemporaryDirectory() as d:
            echo = make_echo(Path(d), policy='supplied-only', allowed=['s1'])
            res = retrieve.build_packet(echo, query='tomatoes garden', mode='talk', max_bytes=4000)
            self.assertNotIn('c2', res['claims_included'])
            self.assertNotIn('s2', res['evidences_included'])
            self.assertNotIn('tomatoes', res['packet'].lower())


if __name__ == '__main__':
    unittest.main()
