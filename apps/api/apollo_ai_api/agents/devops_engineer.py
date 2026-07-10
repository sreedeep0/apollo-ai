from apollo_ai_api.agents.base import AgentContext, AgentResult, BaseAgent
from apollo_ai_api.agents.roles import AgentRole


class DevOpsEngineerAgent(BaseAgent):
    role = AgentRole.DEVOPS_ENGINEER
    display_name = "DevOps Engineer"
    description = (
        "Designs CI/CD pipelines, container orchestration, "
        "infrastructure-as-code, and observability tooling."
    )

    def run(self, context: AgentContext) -> AgentResult:
        objective = context.objective.strip()
        if not objective:
            raise ValueError("DevOps Engineer agent requires a non-empty objective")

        return AgentResult(
            role=self.role,
            summary=f"Prepared DevOps plan for: {objective}",
            artifacts={
                "ci_cd_pipeline": (
                    "Define build, test, lint, security-scan, and deploy stages "
                    "per environment with approval gates."
                ),
                "infrastructure": (
                    "Use Docker Compose for local dev; Terraform or Pulumi "
                    "for cloud provisioning with immutable artifacts."
                ),
                "observability": (
                    "Centralise structured logs, application metrics, "
                    "and health-check endpoints. Alert on error budget SLOs."
                ),
                "secrets_management": (
                    "Inject secrets via environment at deploy time "
                    "from a vault-backed store; never bake into images."
                ),
            },
            next_steps=[
                "Add health-check probes and resource limits "
                "to every container in the Docker Compose stack.",
                "Define a staging environment that mirrors production "
                "with real secrets but restricted access.",
            ],
        )
