import { NavLink, Outlet, useNavigate } from "react-router-dom";

import { clearToken } from "../services/api";

const links = [
  ["/", "Dashboard"],
  ["/import", "Import logs"],
  ["/events", "Events"],
  ["/alerts", "Alerts"],
  ["/rules", "Detection rules"],
];

export function Layout() {
  const navigate = useNavigate();
  const logout = () => {
    clearToken();
    navigate("/login");
  };

  return (
    <div className="min-h-screen lg:flex">
      <aside className="border-b border-slate-200 bg-brand-900 text-white lg:min-h-screen lg:w-64 lg:border-b-0">
        <div className="flex items-center justify-between px-5 py-5 lg:block">
          <div>
            <div className="text-lg font-bold">LogWächter Lite</div>
            <div className="mt-1 text-xs text-blue-200">Defensive log analysis</div>
          </div>
          <button className="text-sm text-blue-100 lg:hidden" onClick={logout}>
            Sign out
          </button>
        </div>
        <nav className="flex gap-1 overflow-x-auto px-3 pb-4 lg:block lg:space-y-1">
          {links.map(([path, label]) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/"}
              className={({ isActive }) =>
                `block whitespace-nowrap rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                  isActive ? "bg-white/15 text-white" : "text-blue-100 hover:bg-white/10"
                }`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <button
          className="mx-5 mt-8 hidden text-sm text-blue-100 hover:text-white lg:block"
          onClick={logout}
        >
          Sign out
        </button>
      </aside>
      <main className="min-w-0 flex-1 p-4 sm:p-6 lg:p-8">
        <div className="mx-auto max-w-7xl">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
