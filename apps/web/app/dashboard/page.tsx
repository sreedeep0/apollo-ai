import { Bot, CirclePlay, Clock3, GitPullRequest, Logs, ShieldAlert } from "lucide-react";

const agents = [
  { name: "Product Manager", status: "Configured", responsibility: "Requirements and acceptance criteria" },
  { name: "Architect", status: "Configured", responsibility: "System design and technical decisions" },
  { name: "Backend Engineer", status: "Configured", responsibility: "API, database, and service implementation" },
  { name: "Frontend Engineer", status: "Configured", responsibility: "User interface and client workflows" },
  { name: "QA Engineer", status: "Configured", responsibility: "Test plans, regression checks, and quality gates" },
  { name: "Security Engineer", status: "Configured", responsibility: "Threat review and secure defaults" },
  { name: "DevOps Engineer", status: "Configured", responsibility: "Runtime, CI, and deployment operations" }
];

const summary = [
  { label: "Active runs", value: "0", icon: CirclePlay },
  { label: "Queued tasks", value: "0", icon: Clock3 },
  { label: "Open reviews", value: "0", icon: GitPullRequest },
  { label: "Security alerts", value: "0", icon: ShieldAlert }
];

export default function DashboardPage() {
  return (
    <main className="min-h-screen bg-cloud text-ink">
      <div className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-ink text-white">
              <Bot size={22} aria-hidden="true" />
            </div>
            <div>
              <p className="text-sm text-slate-500">Workspace</p>
              <h1 className="text-xl font-semibold tracking-normal">Apollo AI Operations</h1>
            </div>
          </div>
          <button className="rounded-md bg-signal px-4 py-2 text-sm font-semibold text-white" type="button">
            New run
          </button>
        </div>
      </div>

      <div className="mx-auto grid max-w-7xl gap-6 px-6 py-6 lg:grid-cols-[1fr_360px]">
        <section className="space-y-6">
          <div className="grid gap-4 md:grid-cols-4">
            {summary.map((item) => (
              <div key={item.label} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <p className="text-sm text-slate-500">{item.label}</p>
                  <item.icon className="text-slate-400" size={18} aria-hidden="true" />
                </div>
                <p className="mt-4 text-3xl font-semibold tracking-normal">{item.value}</p>
              </div>
            ))}
          </div>

          <div className="rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-4">
              <h2 className="text-lg font-semibold">Run queue</h2>
              <p className="text-sm text-slate-500">Agent executions will appear here when work is started.</p>
            </div>
            <div className="grid min-h-64 place-items-center px-5 py-12 text-center">
              <div>
                <CirclePlay className="mx-auto text-slate-300" size={42} aria-hidden="true" />
                <p className="mt-4 font-semibold">No active runs</p>
                <p className="mt-2 max-w-md text-sm leading-6 text-slate-500">
                  Start a run after REST orchestration endpoints are available. This panel is ready for live state.
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div>
                <h2 className="text-lg font-semibold">Live logs</h2>
                <p className="text-sm text-slate-500">WebSocket log streaming connects in milestone 18.</p>
              </div>
              <Logs className="text-slate-400" size={20} aria-hidden="true" />
            </div>
            <div className="min-h-48 bg-slate-950 px-5 py-4 font-mono text-sm text-slate-400">
              <p>Awaiting agent execution stream...</p>
            </div>
          </div>
        </section>

        <aside className="rounded-lg border border-slate-200 bg-white">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-lg font-semibold">Agent roster</h2>
            <p className="text-sm text-slate-500">Configured delivery roles</p>
          </div>
          <div className="divide-y divide-slate-200">
            {agents.map((agent) => (
              <div key={agent.name} className="px-5 py-4">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="font-medium">{agent.name}</p>
                    <p className="mt-1 text-sm leading-6 text-slate-500">{agent.responsibility}</p>
                  </div>
                  <span className="rounded-md bg-teal-50 px-2 py-1 text-xs font-semibold text-teal-700">
                    {agent.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </aside>
      </div>
    </main>
  );
}
