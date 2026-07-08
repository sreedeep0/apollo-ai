import { Activity, Bot, ShieldCheck } from "lucide-react";

const agents = [
  "Product Manager",
  "Architect",
  "Backend Engineer",
  "Frontend Engineer",
  "QA Engineer",
  "Security Engineer",
  "DevOps Engineer"
];

export default function Home() {
  return (
    <main className="min-h-screen bg-cloud text-ink">
      <section className="mx-auto flex min-h-screen max-w-6xl flex-col px-6 py-8">
        <nav className="flex items-center justify-between border-b border-slate-200 pb-5">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-ink text-white">
              <Bot size={22} aria-hidden="true" />
            </div>
            <span className="text-lg font-semibold tracking-normal">Apollo AI</span>
          </div>
          <a
            className="rounded-md bg-ink px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800"
            href="/dashboard"
          >
            Open dashboard
          </a>
        </nav>

        <div className="grid flex-1 items-center gap-10 py-12 lg:grid-cols-[1fr_420px]">
          <div>
            <p className="mb-4 text-sm font-semibold uppercase tracking-wider text-signal">
              AI delivery operations
            </p>
            <h1 className="max-w-3xl text-5xl font-semibold leading-tight tracking-normal text-ink md:text-6xl">
              Apollo AI
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">
              Plan, coordinate, and inspect software delivery work across specialized AI agents with production controls from day one.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <a className="rounded-md bg-signal px-5 py-3 text-sm font-semibold text-white" href="/dashboard">
                Start a workspace
              </a>
              <a className="rounded-md border border-slate-300 px-5 py-3 text-sm font-semibold text-ink" href="/docs">
                View docs
              </a>
            </div>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold">Agent roster</h2>
                <p className="text-sm text-slate-500">Configured delivery roles</p>
              </div>
              <Activity className="text-mint" size={22} aria-hidden="true" />
            </div>
            <div className="space-y-2">
              {agents.map((agent) => (
                <div key={agent} className="flex items-center justify-between rounded-md border border-slate-200 px-3 py-3">
                  <span className="text-sm font-medium">{agent}</span>
                  <ShieldCheck className="text-slate-400" size={18} aria-hidden="true" />
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
