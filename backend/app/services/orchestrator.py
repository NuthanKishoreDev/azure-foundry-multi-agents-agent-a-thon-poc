from app.agents.resolution_agent import recommend
from app.agents.triage_agent import classify
from app.telemetry import event, timed


class Orchestrator:
    def __init__(self, store, invoke=None):
        self.store = store
        self.invoke = invoke

    def process(self, email):
        with timed('agent.execution', agent='triage'):
            triage = classify(email, self.invoke)
        event('agent.confidence', agent='triage', confidence=triage.confidence)
        with timed('agent.execution', agent='resolution'):
            resolution = recommend(email, triage, self.store, self.invoke)
        event('agent.confidence', agent='resolution', confidence=resolution.confidence)
        return {'id': self.store.record(int(resolution.knowledgeArticleId)), 'category': triage.category,
                'priority': triage.priority, 'sentiment': triage.sentiment, 'triageConfidence': triage.confidence,
                'article': resolution.title, 'knowledgeArticleId': resolution.knowledgeArticleId,
                'resolution': resolution.resolution, 'confidence': resolution.confidence,
                'mode': 'foundry' if self.invoke else 'offline'}
