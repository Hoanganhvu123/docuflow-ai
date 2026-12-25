import { FormEvent, useState } from "react";
import { ExternalLink, ShieldCheck } from "lucide-react";
import { Button, Card, Input } from "@docuflow-ai/ui";
import type { AuthSession } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../../../lib/api/client";
import { useAppStore } from "../../../stores/useAppStore";

export function AccountPage() {
  const { session, setSession, flash, setError } = useAppStore();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [busy, setBusy] = useState(false);

  const handleDemo = async () => {
    setBusy(true);
    try {
      const s = await apiRequest<AuthSession>("/auth/demo", { method: "POST" });
      setSession(s);
      flash(`Signed in as ${s.user.email}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Demo login failed");
    } finally {
      setBusy(false);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      if (mode === "register") {
        await apiRequest("/auth/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password, name }),
        });
      }
      const s = await apiRequest<AuthSession>("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      setSession(s);
      setPassword("");
      flash(`Authenticated as ${s.user.email}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <Card className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold">PyForge RS256 JWT Auth</h2>
          <div className="flex gap-1 bg-[#F3F4F6] p-1 rounded-lg text-xs">
            <button
              type="button"
              onClick={() => setMode("login")}
              className={`px-2.5 py-1 rounded-md font-medium ${mode === "login" ? "bg-white text-[#111827]" : "text-[#6B7280]"}`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => setMode("register")}
              className={`px-2.5 py-1 rounded-md font-medium ${mode === "register" ? "bg-white text-[#111827]" : "text-[#6B7280]"}`}
            >
              Sign Up
            </button>
          </div>
        </div>
        <form onSubmit={(e) => void handleSubmit(e)} className="space-y-3">
          {mode === "register" && (
            <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Full name" />
          )}
          <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="counsel@docuflow.ai" />
          <Input type="password" required minLength={6} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password (min 6 chars)" />
          <Button type="submit" className="w-full" disabled={busy}>
            {mode === "login" ? "Sign In with PyForge" : "Create Account"}
          </Button>
        </form>
        <Button variant="secondary" className="w-full" onClick={() => void handleDemo()} disabled={busy}>
          1-Click Demo Counsel Sign-In
        </Button>
      </Card>

      <Card className="space-y-4">
        <div className="flex items-center gap-2">
          <ShieldCheck className="h-4 w-4 text-emerald-600" />
          <h3 className="text-sm font-semibold">Active Session</h3>
        </div>
        {session ? (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-xs text-emerald-900 space-y-1">
            <div><strong>Email:</strong> {session.user.email}</div>
            <div><strong>User ID:</strong> <code className="font-mono">{session.user.id}</code></div>
            <div><strong>RS256 JWT:</strong> <code className="font-mono">{session.accessToken.slice(0, 32)}...</code></div>
          </div>
        ) : (
          <p className="text-xs text-[#6B7280]">No active session yet.</p>
        )}
        <a
          href="http://127.0.0.1:7130/dashboard"
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-[#DC2626] hover:underline"
        >
          Open InsForge-Exact PyForge Admin Dashboard <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </Card>
    </div>
  );
}
