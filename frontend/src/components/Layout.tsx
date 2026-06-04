import { Link, Outlet, useLocation } from "react-router-dom";
import { Shield, LayoutDashboard, Scan, AlertTriangle, BarChart3, History, Settings, LogOut } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { cn } from "@/utils/cn";

const nav = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/scans", icon: Scan, label: "Scan Results" },
  { to: "/vulnerabilities", icon: AlertTriangle, label: "Vulnerabilities" },
  { to: "/analytics", icon: BarChart3, label: "Score Analytics" },
  { to: "/history", icon: History, label: "Historical Scans" },
  { to: "/settings", icon: Settings, label: "Settings" },
];

export default function Layout() {
  const { pathname } = useLocation();
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen flex bg-charcoal-dark">
      <aside className="w-64 border-r border-white/10 bg-charcoal flex flex-col">
        <div className="p-6 flex items-center gap-3 border-b border-white/10">
          <Shield className="w-8 h-8 text-electric" />
          <div>
            <h1 className="font-bold text-sm tracking-wide">SENTINEL</h1>
            <p className="text-xs text-gray-500">SecureCode Analyzer</p>
          </div>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          {nav.map(({ to, icon: Icon, label }) => (
            <Link
              key={to}
              to={to}
              className={cn(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors",
                pathname === to
                  ? "bg-electric/20 text-electric border border-electric/30"
                  : "text-gray-400 hover:text-white hover:bg-white/5"
              )}
            >
              <Icon className="w-4 h-4" />
              {label}
            </Link>
          ))}
        </nav>
        <div className="p-4 border-t border-white/10">
          <p className="text-xs text-gray-500 truncate">{user?.email}</p>
          <p className="text-xs text-electric capitalize mb-3">{user?.role?.replace("_", " ")}</p>
          <button onClick={() => logout()} className="flex items-center gap-2 text-sm text-gray-400 hover:text-white">
            <LogOut className="w-4 h-4" /> Logout
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-auto p-8">
        <Outlet />
      </main>
    </div>
  );
}
