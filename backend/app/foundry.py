"""Keyless client for managed Foundry prompt agents; never substitute local answers on failure."""
import json

from azure.ai.projects import AIProjectClient
from azure.core.exceptions import AzureError
from azure.identity import DefaultAzureCredential
from openai import OpenAIError

from app.config import Settings
from app.telemetry import timed


class Foundry:
    def __init__(self, config: Settings):
        self.credential = DefaultAzureCredential()
        self.project = AIProjectClient(endpoint=config.azure_ai_project_endpoint.rstrip('/'), credential=self.credential)
        self.client = self.project.get_openai_client(max_retries=2, timeout=45.0)
        self.agents = {'triage': (config.triage_agent_name, config.triage_agent_version),
                       'resolution': (config.resolution_agent_name, config.resolution_agent_version)}

    def invoke(self, role: str, payload: dict) -> dict:
        name, version = self.agents[role]
        reference = {'name': name, 'type': 'agent_reference'}
        if version:
            reference['version'] = version
        with timed('prompt.execution', agent=role):
            try:
                response = self.client.responses.create(input=json.dumps(payload, ensure_ascii=False),
                    extra_body={'agent_reference': reference})
                result = json.loads(response.output_text)
                if not isinstance(result, dict):
                    raise ValueError('Expected JSON object')
                return result
            except (OpenAIError, AzureError, ValueError) as exc:
                raise RuntimeError(f'Foundry {role} request failed ({type(exc).__name__})') from None

    def close(self):
        self.client.close()
        self.project.close()
        self.credential.close()
