from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class FrontendEngineerAgent(BaseAgent):
    role = AgentRole.FRONTEND_ENGINEER
    display_name = "Frontend Engineer"
    description = "Plans and implements UI workflows, client state, accessibility, and API integration."

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("Frontend Engineer agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Prepared frontend implementation plan for: {objective}",
            artifacts={
                "ui_plan": "Build task-focused screens with predictable navigation, responsive layout, and clear empty/loading/error states.",
                "state_plan": "Keep server data behind typed API helpers and limit local state to interaction state.",
                "accessibility_plan": "Use semantic landmarks, keyboard-reachable controls, visible focus, and readable contrast.",
            },
            next_steps=[
                "Connect dashboard panels to REST resources.",
                "Add WebSocket log rendering with reconnect and empty-state behavior.",
            ],
        )
