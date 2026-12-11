from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    agent_mode: Literal['offline', 'foundry'] = 'offline'
    database_path: Path = Path('data/service-desk.sqlite3')
    azure_ai_project_endpoint: str = ''
    azure_openai_endpoint: str = ''
    azure_openai_api_version: str = '2025-04-01-preview'
    azure_openai_chat_deployment: str = Field(default='gpt-5.1', min_length=1)
    triage_agent_name: str = 'it-service-desk-email-triage'
    resolution_agent_name: str = 'it-service-desk-email-resolution'
    triage_agent_version: str | None = None
    resolution_agent_version: str | None = None
    applicationinsights_connection_string: str = ''

    @model_validator(mode='after')
    def validate_live(self):
        if self.agent_mode == 'foundry':
            endpoint = urlparse(self.azure_ai_project_endpoint)
            if (endpoint.scheme != 'https' or not endpoint.hostname or endpoint.query or endpoint.fragment
                    or endpoint.username or not endpoint.path.startswith('/api/projects/')
                    or not endpoint.path.removeprefix('/api/projects/').strip('/')):
                raise ValueError('Foundry mode requires an HTTPS AZURE_AI_PROJECT_ENDPOINT ending in /api/projects/<name>')
        return self
