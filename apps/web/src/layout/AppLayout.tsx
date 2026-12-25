import { type ReactNode, useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Bot,
  ExternalLink,
  FileText,
  GitBranch,
  Globe,
  LayoutDashboard,
  LogOut,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  UserCheck,
  Users,
} from "lucide-react";
import { Button } from "@docuflow-ai/ui";
import type { AuthSession } from "@docuflow-ai/shared-schemas";
import { apiRequest } from "../lib/api/client";
import { getTranslations } from "../lib/i18n/translations";
import { useAppStore } from "../stores/useAppStore";

export function AppLayout({ children }: { children: ReactNode }) {
  const { locale, toggleLocale, notice, error, session, setSession, flash, setError } = useAppStore();
  const t = getTranslations(locale);
  const [busy, setBusy] = useState(false);

  const navItems = [
    { to: "/", label: t.nav.overview, icon: LayoutDashboard, end: true },
    { to: "/workflows", label: t.nav.workflows, icon: GitBranch },
    { to: "/documents", label: t.nav.documents, icon: FileText },
    { to: "/analyzer", label: t.nav.analyzer, icon: ShieldAlert },
    { to: "/copilot", label: t.nav.copilot, icon: Bot },
    { to: "/compliance", label: t.nav.compliance, icon: ShieldCheck },
    { to: "/account", label: t.nav.account, icon: Users },
  ];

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

  return (
    <div className="min-h-screen w-full max-w-full overflow-x-hidden bg-[#FAFAFA] text-[#111827] flex flex-col md:flex-row">
      <aside className="hidden md:flex md:w-64 md:flex-col md:border-r md:border-[#E5E7EB] md:bg-white md:sticky md:top-0 md:h-screen shrink-0">
        <div className="flex items-center gap-2.5 border-b border-[#E5E7EB] px-5 py-4">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#DC2626] text-white font-bold text-sm">
            D
          </div>
          <div className="min-w-0">
            <div className="truncate text-sm font-semibold tracking-tight">DocuFlow AI</div>
            <div className="truncate text-[11px] text-[#6B7280]">{t.brandSub}</div>
          </div>
        </div>
        <nav className="flex-1 space-y-1 p-3">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-[#111827] text-white"
                      : "text-[#4B5563] hover:bg-[#F3F4F6] hover:text-[#111827]"
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
        <div className="border-t border-[#E5E7EB] p-4 space-y-2">
          <a
            href="http://127.0.0.1:7130/dashboard"
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-center gap-1.5 rounded-lg border border-[#E5E7EB] bg-[#FAFAFA] px-3 py-2 text-xs font-medium text-[#111827] hover:bg-[#F3F4F6]"
          >
            PyForge Admin <ExternalLink className="h-3.5 w-3.5" />
          </a>
        </div>
      </aside>

      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-[#E5E7EB] bg-white/95 backdrop-blur px-4 sm:px-6 py-3 gap-2">
          <div className="flex items-center gap-2 min-w-0">
            <div className="flex md:hidden h-7 w-7 items-center justify-center rounded-md bg-[#DC2626] text-white font-bold text-xs shrink-0">
              D
            </div>
            <span className="text-sm sm:text-base font-semibold tracking-tight truncate">
              DocuFlow AI
            </span>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Button variant="secondary" size="sm" onClick={toggleLocale}>
              <Globe className="h-3.5 w-3.5" /> {locale.toUpperCase()}
            </Button>
            {session ? (
              <>
                <span className="hidden lg:inline-flex items-center gap-1.5 rounded-full border border-[#E5E7EB] bg-[#FAFAFA] px-3 py-1 text-xs font-medium">
                  <UserCheck className="h-3.5 w-3.5 text-emerald-600" />
                  {session.user.email}
                </span>
                <Button variant="secondary" size="sm" onClick={() => setSession(null)}>
                  <LogOut className="h-3.5 w-3.5" /> {t.signOut}
                </Button>
              </>
            ) : (
              <Button variant="accent" size="sm" onClick={() => void handleDemo()} disabled={busy}>
                <Sparkles className="h-3.5 w-3.5" /> {t.demoLogin}
              </Button>
            )}
          </div>
        </header>

        <nav className="flex md:hidden gap-1.5 overflow-x-auto border-b border-[#E5E7EB] bg-white px-3 py-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `inline-flex shrink-0 items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium ${
                    isActive ? "bg-[#111827] text-white" : "bg-[#F3F4F6] text-[#4B5563]"
                  }`
                }
              >
                <Icon className="h-3.5 w-3.5" />
                {item.label}
              </NavLink>
            );
          })}
        </nav>

        {(notice || error) && (
          <div className="px-4 sm:px-6 pt-3">
            {notice && (
              <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-medium text-emerald-800">
                {notice}
              </div>
            )}
            {error && (
              <div className="rounded-lg border border-red-200 bg-red-50 px-3.5 py-2 text-xs font-medium text-red-800">
                {error}
              </div>
            )}
          </div>
        )}

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto min-w-0">{children}</main>
      </div>
    </div>
  );
}
