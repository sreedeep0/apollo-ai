import { Activity, Bot, GitBranch, LockKeyhole, Radio, ShieldCheck } from "lucide-react";

const agents = [
  "Product Manager",
  "Architect",
  "Backend Engineer",
  "Frontend Engineer",
  "QA Engineer",
  "Security Engineer",
  "DevOps Engineer"
];

const features = [
  { icon: GitBranch, title: "Delivery graph", body: "Trace work from product intent through architecture, implementation, QA, security, and release." },
  { icon: Radio, title: "Live execution", body: "Stream agent logs and execution state while work is running instead of waiting for batch summaries." },
  { icon: LockKeyhole, title: "Production controls", body: "Keep authentication, persistence, auditability, and deployment workflows in the core product path." }
];

export default function Home() {
  return (
    <main className="bg-cloud text-ink">
      <section
        className="relative min-h-[88vh] overflow-hidden bg-ink text-white"
        style={{
          backgroundImage:
            "linear-gradient(90deg, rgba(16,24,40,0.92) 0%, rgba(16,24,40,0.74) 42%, rgba(16,24,40,0.16) 100%), url('/images/apollo-hero.png')",
          backgroundPosition: "center",
          backgroundSize: "cover"
        }}
      >
        <nav className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-white text-ink">
              <Bot size={22} aria-hidden="true" />
            </div>
            <span className="text-lg font-semibold tracking-normal">Apollo AI</span>
          </div>
          <a
            className="rounded-md bg-white px-4 py-2 text-sm font-medium text-ink transition hover:bg-slate-100"
            href="/dashboard"
          >
            Open dashboard
          </a>
        </nav>

        <div className="mx-auto flex max-w-6xl px-6 pb-16 pt-14 md:pt-24">
          <div className="max-w-3xl">
            <p className="mb-4 text-sm font-semibold uppercase tracking-wider text-teal-200">
              AI delivery operations
            </p>
            <h1 className="max-w-3xl text-5xl font-semibold leading-tight tracking-normal md:text-7xl">
              Apollo AI
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-100">
              Coordinate specialized AI agents across product, architecture, engineering, QA, security, and operations with production controls from day one.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <a className="rounded-md bg-teal-400 px-5 py-3 text-sm font-semibold text-ink" href="/dashboard">
                Start a workspace
              </a>
              <a className="rounded-md border border-white/40 px-5 py-3 text-sm font-semibold text-white" href="/docs">
                View docs
              </a>
            </div>
          </div>
        </div>
      </section>

      <section className="border-b border-slate-200 bg-white">
        <div className="mx-auto grid max-w-6xl gap-6 px-6 py-10 md:grid-cols-3">
          {features.map((feature) => (
            <div key={feature.title} className="rounded-lg border border-slate-200 p-5">
              <feature.icon className="mb-4 text-signal" size={24} aria-hidden="true" />
              <h2 className="text-lg font-semibold">{feature.title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-600">{feature.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto grid max-w-6xl gap-8 px-6 py-12 lg:grid-cols-[1fr_420px]">
        <div>
          <p className="text-sm font-semibold uppercase tracking-wider text-signal">Agent roster</p>
          <h2 className="mt-3 text-3xl font-semibold tracking-normal">Built for real delivery teams</h2>
          <p className="mt-4 max-w-2xl leading-7 text-slate-600">
            Apollo AI treats agents as accountable collaborators with explicit roles, state, logs, and review points.
          </p>
        </div>
        <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <span className="text-base font-semibold">Configured roles</span>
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
      </section>
    </main>
  );
}
