"""Repeatable offline regression baseline, not a semantic or human quality assessment."""
import argparse
import json
import re
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from app.database.db import Store
from app.database.seed_data import ARTICLES
from app.services.orchestrator import Orchestrator

ROOT = Path(__file__).parent


def words(text):
    return set(re.findall(r'\b\w+\b', text.lower()))


def evaluate():
    dataset = json.loads((ROOT/'emails.json').read_text(encoding='utf-8-sig'))
    if len(dataset) != 100 or len({s['email'] for s in dataset}) != 100:
        raise ValueError('Expected 100 distinct labeled emails')
    rows = []
    sources = {r[0]: r for r in ARTICLES}
    with TemporaryDirectory() as directory:
        store = Store(Path(directory)/'evaluation.sqlite')
        store.initialize()
        orchestrator = Orchestrator(store)
        for i, sample in enumerate(dataset, start=1):
            answer = orchestrator.process(sample['email'])
            article_id = int(answer['knowledgeArticleId'])
            source = sources[article_id]
            reply = answer['resolution'].strip()
            tokens = words(reply)
            rows.append({'case': i, 'predictedCategory':answer['category'], 'predictedArticleId': article_id,
                         'scores': {'categoryAccuracy': int(answer['category'] == sample['category']),
                         'groundedness': len(tokens & words(source[3])) / max(1,len(tokens)),
                         'relevance': int(article_id == sample['articleId']),
                         'taskAdherence': int(bool(reply) and answer['article'] == source[2] and answer['priority'] in {'Low','Medium','High','Critical'} and 0 <= answer['confidence'] <= 1),
                         'fluency': int(bool(re.match(r'^[A-Z]', reply)) and reply.endswith(('.', '!', '?')) and len(reply.split()) >= 5)}})
    return {'mode':'offline','samples':len(rows),'method':'Exact category and gold article match; lexical grounding, output-contract adherence and sentence-form fluency proxies. Not a live-model evaluation.',
            'metrics':{k:round(mean(r['scores'][k] for r in rows),4) for k in rows[0]['scores']},'cases':rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'report.json')
    args = parser.parse_args()
    report = evaluate()
    args.output.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report['metrics']))
