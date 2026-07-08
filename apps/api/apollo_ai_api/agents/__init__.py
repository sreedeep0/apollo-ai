from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.product_manager import ProductManagerAgent
from apollo_ai_api.agents.registry import AgentRegistry, agent_registry
from apollo_ai_api.agents.roles import AgentRole

agent_registry.register(ProductManagerAgent())

__all__ = [
    "AgentContext",
    "AgentRegistry",
    "AgentResult",
    "AgentRole",
    "BaseAgent",
    "ProductManagerAgent",
    "agent_registry",
]
