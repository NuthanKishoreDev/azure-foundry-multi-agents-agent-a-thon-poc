from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from app.config import Settings
from app.database.db import Store
from app.main import create_app
from app.services.orchestrator import Orchestrator


def test_offline_review_survives_restart(tmp_path):
    config = Settings(_env_file=None, database_path=tmp_path/'kb.sqlite', agent_mode='offline')
    with TestClient(create_app(config)) as api:
        assert api.get('/health').json() == {'status': 'ok', 'mode': 'offline'}
        assert api.post('/api/process-email', json={'email': '   '}).status_code == 422
        reply = api.post('/api/process-email', json={'email': 'The VPN certificate expired.'})
        assert reply.status_code == 200 and reply.headers['x-request-id']
        data = reply.json()
        assert (data['category'], data['knowledgeArticleId']) == ('VPN Support', '7')
        url = f"/api/cases/{data['id']}/decision"
        assert api.post(url,json={'decision':'approved'}).status_code == 200
    with TestClient(create_app(config)) as api:
        assert api.post(url,json={'decision':'approved'}).status_code == 200
        assert api.post(url,json={'decision':'escalated'}).status_code == 409
        assert api.post(f'/api/cases/{uuid4()}/decision',json={'decision':'escalated'}).status_code == 404


def test_live_agent_cannot_cite_unknown_article(tmp_path):
    store = Store(tmp_path/'kb.sqlite')
    store.initialize()
    def invoke(role, payload):
        if role == 'triage':
            return {'category':'VPN Support','priority':'Medium','sentiment':'Neutral','routeTo':'ResolutionAgent','confidence':.8}
        assert payload['articles'] and payload['classification']['category'] == 'VPN Support'
        return {'knowledgeArticleId':'999','title':'Made up','resolution':'Bad reference.','confidence':1}
    with pytest.raises(ValueError, match='outside retrieval'):
        Orchestrator(store,invoke).process('VPN is down')
