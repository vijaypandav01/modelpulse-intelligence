import { NavLink, Outlet, useNavigate } from "react-router-dom"
import { useAuth } from "@/hooks/useAuth"

const navItems = [
  { to: "/", label: "Dashboard", icon: "▦" },
  { to: "/projects", label: "Projects", icon: "◫" },
  { to: "/datasets", label: "Datasets", icon: "▤" },
  { to: "/models", label: "Models", icon: "◈" },
  { to: "/evaluations", label: "Evaluations", icon: "✓" },
  { to: "/compare", label: "Compare", icon: "⇄" },
  { to: "/analytics", label: "Analytics", icon: "◔" },
  { to: "/reports", label: "Reports", icon: "⭳" },
  { to: "/settings", label: "Settings", icon: "⚙" },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate("/login")
  }

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-64 shrink-0 border-r border-border/70 bg-panel/60 px-4 py-6 lg:block">
        <div className="mb-8 flex items-center gap-3 px-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/15 text-xl text-primary">
            ⚡
          </div>
          <div>
            <p className="font-bold leading-tight text-white">ModelPulse</p>
            <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-primary/80">
              Intelligence
            </p>
          </div>
        </div>

        <nav className="space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                  isActive
                    ? "bg-primary/15 font-semibold text-white"
                    : "text-muted hover:bg-white/5 hover:text-white"
                }`
              }
            >
              <span className="w-5 text-center text-base">{item.icon}</span>
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-40 border-b border-border/70 bg-background/80 backdrop-blur">
          <div className="flex h-16 items-center justify-between px-4 sm:px-6">
            <div className="flex items-center gap-3 lg:hidden">
              <span className="text-xl text-primary">⚡</span>
              <span className="font-bold text-white">
                ModelPulse <span className="font-normal text-muted">Intelligence</span>
              </span>
            </div>

            <div className="ml-auto flex items-center gap-3">
              <div className="hidden text-right sm:block">
                <p className="text-sm font-medium text-white">
                  {user?.full_name || user?.email}
                </p>
                <p className="text-xs capitalize text-muted">{user?.role}</p>
              </div>
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary/20 text-sm font-bold text-primary">
                {(user?.full_name || user?.email || "U").charAt(0).toUpperCase()}
              </div>
              <button className="btn-ghost !px-3 !py-1.5 text-xs" onClick={handleLogout}>
                Sign out
              </button>
            </div>
          </div>

          <nav className="flex gap-1 overflow-x-auto border-t border-border/50 px-2 py-2 lg:hidden">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `whitespace-nowrap rounded-md px-3 py-1.5 text-xs ${
                    isActive ? "bg-primary/15 text-white" : "text-muted"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:py-8">
          <Outlet />
        </main>

        <footer className="border-t border-border/60 px-6 py-4 text-xs text-muted">
          ModelPulse Intelligence · AI Evaluation & Benchmarking · API{" "}
          <a
            className="text-primary hover:underline"
            href="http://127.0.0.1:8001/docs"
            target="_blank"
            rel="noreferrer"
          >
            API docs
          </a>
        </footer>
      </div>
    </div>
  )
}
