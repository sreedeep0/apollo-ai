from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class ProductManagerAgent(BaseAgent):
    role = AgentRole.PRODUCT_MANAGER
    display_name = "Product Manager"
    description = "Turns objectives into product scope, acceptance criteria, and delivery risks."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("Product Manager agent requires a non-empty objective")

        acceptance_criteria = [
            "The user goal is expressed as testable product behavior.",
            "Primary user workflow, edge cases, and failure states are documented.",
            "The scope identifies what is explicitly out of bounds for the current delivery.",
        ]

        return AgentResult(
            role=self.role,
            summary=f"Defined product scope for: {objective}",
            artifacts={
                "problem_statement": objective,
                "acceptance_criteria": "\n".join(f"- {item}" for item in acceptance_criteria),
                "risk_register": "- Ambiguous user intent\n- Missing success metrics\n- Unvalidated workflow assumptions",
            },
            next_steps=[
                "Review acceptance criteria with architecture and QA roles.",
                "Confirm success metrics before implementation begins.",
            ],
        )
