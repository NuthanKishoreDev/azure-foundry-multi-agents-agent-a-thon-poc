from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.config import Settings
from app.database.db import Store
from app.services.orchestrator import Orchestrator
from app.telemetry import configure, event, request_id, timed


def create_app(settings: Settings | None = None):
    @asynccontextmanager
    async def lifespan(app):
        config = settings or Settings()
        if config.agent_mode == 'foundry' or config.applicationinsights_connection_string:
            import truststore
            truststore.inject_into_ssl()
        configure(config.applicationinsights_connection_string)
        store = Store(str(config.database_path))
        store.initialize()
        live = None
        if config.agent_mode == 'foundry':
            from app.foundry import Foundry
            live = Foundry(config)
        app.state.settings = config
        app.state.store = store
        app.state.orchestrator = Orchestrator(store, live.invoke if live else None)
        try:
            yield
        finally:
            if live:
                live.close()

    app = FastAPI(title='IT Service Desk Email Automation Copilot', lifespan=lifespan)

    @app.middleware('http')
    async def log_request(request: Request, call_next):
        rid = str(uuid4())
        token = request_id.set(rid)
        try:
            with timed('api.response', method=request.method):
                response = await call_next(request)
                route = request.scope.get('route')
                event('api.error' if response.status_code >= 400 else 'api.complete',
                      route=getattr(route, 'path', 'static'), status=response.status_code)
                response.headers['X-Request-ID'] = rid
                return response
        finally:
            request_id.reset(token)

    app.include_router(router)
    assets = Path(__file__).resolve().parents[2] / 'frontend' / 'dist'
    if assets.is_dir():
        app.mount('/', StaticFiles(directory=assets, html=True), name='dashboard')
    return app


app = create_app()
