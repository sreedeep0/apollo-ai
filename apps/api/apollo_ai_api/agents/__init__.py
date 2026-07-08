from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.architect import ArchitectAgent
from apollo_ai_api.agents.backend_engineer import BackendEngineerAgent
from apollo_ai_api.agents.frontend_engineer import FrontendEngineerAgent
from apollo_ai_api.agents.product_manager import ProductManagerAgent
from apollo_ai_api.agents.registry import AgentRegistry, agent_registry
from apollo_ai_api.agents.roles import AgentRole

agent_registry.register(ProductManagerAgent())
agent_registry.register(ArchitectAgent())
agent_registry.register(BackendEngineerAgent())
agent_registry.register(FrontendEngineerAgent())

__all__ = [
    "AgentContext",
    "AgentRegistry",
    "AgentResult",
    "AgentRole",
    "ArchitectAgent",
    "BackendEngineerAgent",
    "BaseAgent",
    "FrontendEngineerAgent",
    "ProductManagerAgent",
    "agent_registry",
]
