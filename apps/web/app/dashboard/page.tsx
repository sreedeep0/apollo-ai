"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import {
  Bot,
  CirclePlay,
  Clock3,
  History,
  Logs,
  ShieldAlert,
  Wifi,
  WifiOff,
} from "lucide-react";

import type { ConnectionState } from "../../lib/use-log-stream";
import { useLogStream } from "../../lib/use-log-stream";

// ── Agent roster (static) ───────────────────────────────────────────────────

const agents = [
  { name: "Product Manager", status: "Configured", responsibility: "Requirements and acceptance criteria" },
  { name: "Architect", status: "Configured", responsibility: "System design and technical decisions" },
  { name: "Backend Engineer", status: "Configured", responsibility: "API, database, and service implementation" },
  { name: "Frontend Engineer", status: "Configured", responsibility: "User interface and client workflows" },
  { name: "QA Engineer", status: "Configured", responsibility: "Test plans, regression checks, and quality gates" },
  { name: "Security Engineer", status: "Configured", responsibility: "Threat review and secure defaults" },
  { name: "DevOps Engineer", status: "Configured", responsibility: "Runtime, CI, and deployment operations" },
];

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// ── Types ───────────────────────────────────────────────────────────────────

interface Workspace {
  id: string;
  name: string;
}

interface RunSummary {
  id: string;
  objective: string;
  status: string;
  created_at: string;
}

// ── Helpers ─────────────────────────────────────────────────────────────────

function connectionBadge(state: ConnectionState) {
  switch (state) {
    case "connected":
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-teal-50 px-2 py-1 text-xs font-semibold text-teal-700">
          <Wifi size={12} /> Live
        </span>
      );
    case "connecting":
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-amber-50 px-2 py-1 text-xs font-semibold text-amber-700">
          <Wifi size={12} className="animate-pulse" /> Connecting…
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-red-50 px-2 py-1 text-xs font-semibold text-red-700">
          <WifiOff size={12} /> Disconnected
        </span>
      );
  }
}

function levelBadge(level: string) {
  const styles: Record<string, string> = {
    info: "bg-slate-700 text-slate-200",
    success: "bg-teal-900/60 text-teal-300",
    warning: "bg-amber-900/60 text-amber-300",
    error: "bg-red-900/60 text-red-300",
  };
  const label = level.charAt(0).toUpperCase() + level.slice(1);
  return (
    <span className={`inline-block w-16 shrink-0 rounded px-1.5 py-0.5 text-center text-xs font-medium ${styles[level] ?? styles.info}`}>
      {label}
    </span>
  );
}

function agentBadge(role: string | null) {
  if (!role) return null;
  const short = role.replace(/_/g, " ");
  return (
    <span className="shrink-0 truncate text-xs text-slate-500 max-w-32" title={short}>
      {short}
    </span>
  );
}

function statusDot(status: string) {
  switch (status) {
    case "completed":
      return <span className="h-2 w-2 rounded-full bg-teal-500" />;
    case "running":
      return <span className="h-2 w-2 animate-pulse rounded-full bg-amber-400" />;
    case "failed":
      return <span className="h-2 w-2 rounded-full bg-red-400" />;
    default:
      return <span className="h-2 w-2 rounded-full bg-slate-200" />;
  }
}

// ── Page ────────────────────────────────────────────────────────────────────

export default function DashboardPage() {
  const { logs, connectionState, clearLogs } = useLogStream();
  const logEndRef = useRef<HTMLDivElement>(null);
  const [workspaceId, setWorkspaceId] = useState<string | null>(null);
  const [pastRuns, setPastRuns] = useState<RunSummary[]>([]);
  const [isLoadingWorkspace, setIsLoadingWorkspace] = useState(true);

  // Auto-scroll to the latest log entry after new data arrives.
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs.length]);

  // Fetch or initialise a workspace on mount.
  useEffect(() => {
    async function init() {
      try {
        const res = await fetch(`${API_BASE}/api/v1/workspaces`, { credentials: "include" });
        if (res.ok) {
          const workspaces: Workspace[] = await res.json();
          if (workspaces.length > 0) {
            setWorkspaceId(workspaces[0].id);
            await loadPastRuns(workspaces[0].id);
          }
        }
      } catch {
        // Auth not available — will fall through to the demo endpoint.
      } finally {
        setIsLoadingWorkspace(false);
      }
    }
    init();
  }, []);

  async function loadPastRuns(id: string) {
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspaces/${id}/runs`, { credentials: "include" });
      if (res.ok) {
        const runs: RunSummary[] = await res.json();
        setPastRuns(runs);
      }
    } catch {
      // Silently fail.
    }
  }

  const activeRunCount = logs.filter(
    (l) => l.payload?.step === "agent_start" || l.payload?.step === "pipeline_start"
  ).length;

  const handleNewRun = async () => {
    try {
      if (workspaceId) {
        // Production path — use the REST API.
        await fetch(`${API_BASE}/api/v1/workspaces/${workspaceId}/runs`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ objective: "Implement user authentication workflow" }),
        });
        await loadPastRuns(workspaceId);
      } else {
        // Dev path — use the unauthenticated demo endpoint.
        await fetch(`${API_BASE}/api/v1/runs/mock`, { method: "POST" });
      }
    } catch {
      // API unavailable — silently fail; logs will reconnect on next attempt
    }
  };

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
          <button
            className="rounded-md bg-signal px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-700"
            type="button"
            onClick={handleNewRun}
          >
            New run
          </button>
        </div>
      </div>

      <div className="mx-auto grid max-w-7xl gap-6 px-6 py-6 lg:grid-cols-[1fr_360px]">
        <section className="space-y-6">
          {/* ── Summary cards ─────────────────────────────────────── */}
          <div className="grid gap-4 md:grid-cols-4">
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">Active runs</p>
                <CirclePlay className="text-slate-400" size={18} aria-hidden="true" />
              </div>
              <p className="mt-4 text-3xl font-semibold tracking-normal">
                {activeRunCount > 0 ? activeRunCount : logs.length === 0 ? "0" : "1"}
              </p>
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">Log events</p>
                <Logs className="text-slate-400" size={18} aria-hidden="true" />
              </div>
              <p className="mt-4 text-3xl font-semibold tracking-normal">{logs.length}</p>
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">Connection</p>
                <Clock3 className="text-slate-400" size={18} aria-hidden="true" />
              </div>
              <div className="mt-4">{connectionBadge(connectionState)}</div>
            </div>
            <div className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-500">Security alerts</p>
                <ShieldAlert className="text-slate-400" size={18} aria-hidden="true" />
              </div>
              <p className="mt-4 text-3xl font-semibold tracking-normal">0</p>
            </div>
          </div>

          {/* ── Run queue ──────────────────────────────────────────── */}
          <div className="rounded-lg border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-5 py-4">
              <h2 className="text-lg font-semibold">Run queue</h2>
              <p className="text-sm text-slate-500">Agent executions appear here when work is started.</p>
            </div>
            <div className="min-h-64 px-5 py-6">
              {logs.length > 0 && (
                <div className="mb-6">
                  <p className="text-sm font-medium text-slate-700">
                    Pipeline in progress…
                  </p>
                  <div className="mt-3 space-y-1.5">
                    {["product_manager", "architect", "backend_engineer", "frontend_engineer", "qa_engineer", "security_engineer", "devops_engineer"].map((role) => {
                      const completed = logs.some(
                        (l) => l.agent_role === role && l.payload?.step === "agent_complete"
                      );
                      const running = logs.some(
                        (l) => l.agent_role === role && l.payload?.step === "agent_start"
                      );
                      return (
                        <div key={role} className="flex items-center gap-3 text-sm">
                          <span
                            className={`h-2 w-2 rounded-full ${
                              completed
                                ? "bg-teal-500"
                                : running
                                  ? "bg-amber-400 animate-pulse"
                                  : "bg-slate-200"
                            }`}
                          />
                          <span className={completed ? "text-slate-500" : "text-slate-700"}>
                            {role.replace(/_/g, " ")}
                          </span>
                          {completed && <span className="text-xs text-teal-600">Done</span>}
                          {running && !completed && <span className="text-xs text-amber-600">Running…</span>}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {pastRuns.length > 0 && (
                <div>
                  <p className="mb-3 text-sm font-medium text-slate-700">
                    <History size={14} className="inline me-1" />
                    Past runs
                  </p>
                  <div className="space-y-2">
                    {pastRuns.slice(0, 5).map((run) => (
                      <div key={run.id} className="flex items-center gap-3 text-sm">
                        {statusDot(run.status)}
                        <span className="truncate text-slate-600 max-w-64">
                          {run.objective}
                        </span>
                        <span className="ml-auto shrink-0 text-xs capitalize text-slate-400">
                          {run.status}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {logs.length === 0 && pastRuns.length === 0 && (
                <div className="grid place-items-center py-6 text-center">
                  <CirclePlay className="mx-auto text-slate-300" size={42} aria-hidden="true" />
                  <p className="mt-4 font-semibold">No active runs</p>
                  <p className="mt-2 max-w-md text-sm leading-6 text-slate-500">
                    Click <strong>New run</strong> to start a {workspaceId ? "pipeline" : "demo"} and watch live logs stream in.
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* ── Live logs ──────────────────────────────────────────── */}
          <div className="rounded-lg border border-slate-200 bg-white">
            <div className="flex items-center justify-between border-b border-slate-200 px-5 py-4">
              <div className="flex items-center gap-3">
                <h2 className="text-lg font-semibold">Live logs</h2>
                {connectionBadge(connectionState)}
              </div>
              <div className="flex items-center gap-2">
                {logs.length > 0 && (
                  <button
                    className="rounded-md px-2.5 py-1 text-xs font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-700"
                    type="button"
                    onClick={clearLogs}
                  >
                    Clear
                  </button>
                )}
                <Logs className="text-slate-400" size={20} aria-hidden="true" />
              </div>
            </div>

            <div className="min-h-48 max-h-96 overflow-y-auto bg-slate-950 px-4 py-3 font-mono text-sm leading-relaxed">
              {logs.length === 0 ? (
                <p className="text-slate-500">
                  {connectionState === "connected"
                    ? "Waiting for agent execution events…"
                    : connectionState === "connecting"
                      ? "Connecting to log stream…"
                      : "Disconnected. Check that the API server is running."}
                </p>
              ) : (
                <>
                  {logs.map((entry) => (
                    <div key={entry.id} className="flex items-start gap-2 py-0.5">
                      <span className="shrink-0 text-slate-600">
                        {new Date(entry.timestamp).toLocaleTimeString()}
                      </span>
                      {levelBadge(entry.level)}
                      {agentBadge(entry.agent_role)}
                      <span
                        className={
                          entry.level === "success"
                            ? "text-teal-300"
                            : entry.level === "error"
                              ? "text-red-300"
                              : entry.level === "warning"
                                ? "text-amber-300"
                                : "text-slate-300"
                        }
                      >
                        {entry.message}
                      </span>
                    </div>
                  ))}
                  <div ref={logEndRef} />
                </>
              )}
            </div>
          </div>
        </section>

        {/* ── Agent roster sidebar ────────────────────────────────── */}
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
