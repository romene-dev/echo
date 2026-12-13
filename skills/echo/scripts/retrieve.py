#!/usr/bin/env python3
"""Pack a query-focused, budget-bounded context slice of an echo profile.

Offline, standard-library only. Ranks permitted claims and linked evidence
records with BM25, always keeps the voice card ("How they speak") and knowledge
boundary intact, and respects supplied-only source allowlists.
"""
import argparse
import json
import math
from pathlib import Path
import re
import sys

STOPWORDS = {
    'a', 'about', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'can', 'do',
    'does', 'for', 'from', 'get', 'give', 'have', 'he', 'her', 'him', 'his',
    'how', 'i', 'if', 'in', 'into', 'is', 'it', 'its', 'me', 'my', 'of', 'on',
    'or', 'our', 'she', 'should', 'so', 'take', 'tell', 'that', 'the', 'their',
    'them', 'they', 'think', 'this', 'to', 'us', 'was', 'we', 'what', 'when',
    'where', 'which', 'who', 'why', 'with', 'would', 'you', 'your',
}


def stem(word):
    for suffix in ('ations', 'ation', 'izing', 'ising', 'ized', 'ised', 'ing', 'ment', 'ness', 'ity', 'ies', 'ed', 'es', 'ly', 's'):
        if len(word) - len(suffix) >= 4 and word.endswith(suffix):
            word = word[:-len(suffix)]
            break
    if len(word) >= 5 and word.endswith('e'):
        word = word[:-1]
    return word


def tokenize(text):
    return [stem(w) for w in re.findall(r'[a-z0-9]+', (text or '').lower()) if len(w) > 1 and w not in STOPWORDS]


def section(text, heading):
    match = re.search(r'^##\s+' + re.escape(heading) + r'\s*$(.*?)(?=^##\s|\Z)', text, re.M | re.S)
    body = match.group(1).strip() if match else ''
    return '' if body.startswith('<') else body


def read_text(path):
    return path.read_text(encoding='utf-8') if path.is_file() else ''


def load_jsonl(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def permitted_sources(manifest, sources):
    if manifest.get('source_policy') != 'supplied-only':
        return {s['id']: s for s in sources}
    allowed = set(manifest.get('allowed_sources', []))
    return {
        s['id']: s for s in sources
        if any(s.get(k) in allowed for k in ('id', 'url', 'locator') if s.get(k))
    }


def evidence_file(root, source, schema):
    if schema == 1:
        rel = Path('evidence') / f"{source['id']}.md"
    else:
        rel = Path(source.get('evidence_path', ''))
    if not str(rel):
        return None
    target = (root / rel).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        return None
    return target


def bm25_rank(query_tokens, docs):
    if not query_tokens or not docs:
        return [(0.0, i) for i in range(len(docs))]
    n = len(docs)
    avgdl = sum(len(d) for d in docs) / n or 1.0
    df = {}
    for d in docs:
        for t in set(d):
            df[t] = df.get(t, 0) + 1
    k1, b = 1.5, 0.75
    scored = []
    for i, d in enumerate(docs):
        dl = len(d)
        tf = {}
        for t in d:
            tf[t] = tf.get(t, 0) + 1
        score = 0.0
        for q in query_tokens:
            f = tf.get(q, 0)
            if not f:
                continue
            idf = math.log(1.0 + (n - df.get(q, 0) + 0.5) / (df.get(q, 0) + 0.5))
            score += idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / avgdl))
        scored.append((score, i))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored


def profile_total_bytes(root):
    total = 0
    for p in root.rglob('*'):
        if p.is_file() and '.internal' not in p.relative_to(root).parts:
            total += len(p.read_bytes())
    return total


def trim_to_budget(parts, max_bytes):
    out = []
    used = 0
    for block in parts:
        if not block:
            continue
        chunk = (block + '\n\n')
        size = len(chunk.encode('utf-8'))
        if used + size <= max_bytes:
            out.append(block)
            used += size
        else:
            remain = max_bytes - used - 20
            if remain > 120:
                encoded = block.encode('utf-8')[:remain].decode('utf-8', errors='ignore').rstrip()
                out.append(encoded + '\n[...]')
            break
    return '\n\n'.join(out).rstrip() + '\n'


def build_packet(echo_dir, query='', mode='talk', max_bytes=5000, top_k=6):
    root = Path(echo_dir).resolve()
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    schema = manifest.get('schema_version', 1)
    sources_raw = load_jsonl(root / 'sources.jsonl')
    claims_raw = load_jsonl(root / 'claims.jsonl')
    sources = permitted_sources(manifest, sources_raw)
    claims = [c for c in claims_raw if c.get('source_ids') and all(sid in sources for sid in c['source_ids'])]

    philosophy = read_text(root / 'philosophy.md')
    psychology = read_text(root / 'psychology.md')
    voice = section(psychology, 'How they speak')
    knowledge = manifest.get('knowledge', {})

    grounding_note = (
        'Grounding: tie each finding only to a listed principle or rejection; label general correctness notes separately.'
        if mode == 'work' else
        'Grounding: use only the names, dates, and details in these records; do not add unverified outside names or generalize specific anecdotes.'
    )
    header_lines = [
        f"# Echo context: {manifest['name']} ({mode} mode)",
        f"Policy: {manifest.get('source_policy', 'unknown')} | Knowledge: {knowledge.get('default_mode', 'their_world')} (as_of: {knowledge.get('as_of')})",
        grounding_note,
    ]
    blocks = ['\n'.join(header_lines)]
    if voice:
        blocks.append('## How they speak\n' + voice)

    ev_cache = {}
    for sid, s in sources.items():
        path = evidence_file(root, s, schema)
        ev_cache[sid] = read_text(path) if path else ''

    q_tokens = tokenize(query)
    selected_claims = []
    selected_evidences = []

    if mode == 'work':
        for heading in ('Working principles', 'Questions they ask', 'What they reject'):
            body = section(philosophy, heading)
            if body:
                blocks.append(f'## {heading}\n{body}')
    if q_tokens and claims:
        phil_lines = philosophy.splitlines()
        docs = []
        for c in claims:
            cid = c['id']
            linked_phil = ' '.join(l for l in phil_lines if re.search(r'\b' + re.escape(cid) + r'\b', l))
            ev_text = ' '.join(sources[sid].get('title', '') + ' ' + ev_cache.get(sid, '') for sid in c['source_ids'])
            docs.append(tokenize(f"{c.get('text', '')} {c.get('topic', '')} {c.get('subject', '')} {linked_phil} {ev_text}"))
        ranked = bm25_rank(q_tokens, docs)
        hits = [claims[i] for score, i in ranked if score > 0][:top_k]
        if not hits and mode == 'talk':
            hits = claims[:min(top_k, len(claims))]
        if hits:
            claim_lines = ['## Relevant claims']
            seen_sids = []
            for c in hits:
                selected_claims.append(c['id'])
                sids = ', '.join(c['source_ids'])
                claim_lines.append(f"- [{c['id']}] ({c.get('date') or 'undated'}, {c.get('category', 'claim')}, {sids}) {c['text']}")
                for sid in c['source_ids']:
                    if sid not in seen_sids:
                        seen_sids.append(sid)
            blocks.append('\n'.join(claim_lines))
            ev_lines = ['## Linked evidence excerpts']
            for sid in seen_sids[:4]:
                text = ev_cache.get(sid, '').strip()
                if text:
                    selected_evidences.append(sid)
                    excerpt = text[:900].rstrip() + ('...' if len(text) > 900 else '')
                    ev_lines.append(f"### {sid}: {sources[sid].get('title', sid)}\n{excerpt}")
            if len(ev_lines) > 1:
                blocks.append('\n\n'.join(ev_lines))
    elif mode == 'talk' and philosophy:
        intro = philosophy.split('## ', 1)[0].strip()
        if intro:
            blocks.append(intro)

    packet = trim_to_budget(blocks, max_bytes)
    full_bytes = profile_total_bytes(root)
    pkt_bytes = len(packet.encode('utf-8'))
    saved = max(0, full_bytes - pkt_bytes)
    return {
        'echo_id': manifest['id'],
        'mode': mode,
        'query': query,
        'full_profile_bytes': full_bytes,
        'packet_bytes': pkt_bytes,
        'saved_bytes': saved,
        'saved_pct': round((saved / full_bytes) * 100, 1) if full_bytes else 0.0,
        'claims_included': selected_claims,
        'evidences_included': selected_evidences,
        'packet': packet,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('echo', help='Path to the echo folder, e.g. echoes/<slug>')
    p.add_argument('--query', default='', help='Current user question or topic')
    p.add_argument('--mode', choices=['talk', 'work'], default='talk')
    p.add_argument('--max-bytes', type=int, default=5000, help='Maximum UTF-8 byte budget for the packet')
    p.add_argument('--top-k', type=int, default=6, help='Maximum ranked claims to include')
    p.add_argument('--json', action='store_true', help='Output structured JSON with stats and packet')
    a = p.parse_args()
    result = build_packet(a.echo, a.query, a.mode, a.max_bytes, a.top_k)
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        sys.stdout.write(result['packet'])


if __name__ == '__main__':
    main()
