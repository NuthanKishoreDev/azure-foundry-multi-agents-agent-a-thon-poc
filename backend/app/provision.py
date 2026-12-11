"""Create the two prompt agents explicitly; reuse matching definitions and never replace others."""
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.core.exceptions import ResourceNotFoundError
from azure.identity import DefaultAzureCredential

from app.agents.triage_agent import TRIAGE_INSTRUCTIONS
from app.agents.resolution_agent import RESOLUTION_INSTRUCTIONS
from app.config import Settings


def main():
    import truststore
    truststore.inject_into_ssl()
    settings = Settings(agent_mode='foundry')
    with DefaultAzureCredential() as credential, AIProjectClient(
        endpoint=settings.azure_ai_project_endpoint, credential=credential, retry_total=1
    ) as project:
        for name, instructions in [(settings.triage_agent_name, TRIAGE_INSTRUCTIONS),
                                   (settings.resolution_agent_name, RESOLUTION_INSTRUCTIONS)]:
            try:
                existing = project.agents.get(name)
            except ResourceNotFoundError:
                agent = project.agents.create_version(name, definition=PromptAgentDefinition(
                    model=settings.azure_openai_chat_deployment, instructions=instructions))
            else:
                agent = existing.versions.latest
                if agent.definition.model != settings.azure_openai_chat_deployment or agent.definition.instructions != instructions:
                    raise SystemExit(f'{name} exists with a different definition. Choose a different agent name.')
            print(f'{name} version {agent.version}')


if __name__ == '__main__':
    main()
