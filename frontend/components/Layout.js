import Link from "next/link";

export default function Layout({ children }) {
  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      <aside className="w-56 bg-slate-900 border-r border-slate-800 flex flex-col shrink-0">
        <div className="px-3 py-4 border-b border-slate-800">
          <h1 className="text-base font-semibold tracking-tight text-slate-100">
            Family Deal Radar
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            School holiday flights from Ireland
          </p>
        </div>
        <nav className="flex-1 px-2 py-3 space-y-0.5 text-sm">
          <NavItem href="/">Dashboard</NavItem>
          <NavItem href="/explorer">Explorer</NavItem>
          <NavItem href="/saved">Saved & history</NavItem>
        </nav>
      </aside>
      <main className="flex-1 flex flex-col min-w-0">
        <div className="flex-1 overflow-auto">{children}</div>
      </main>
    </div>
  );
}

function NavItem({ href, children }) {
  return (
    <Link
      href={href}
      className="block px-3 py-2 rounded-md text-slate-300 hover:bg-slate-800 hover:text-white transition"
    >
      {children}
    </Link>
  );
}
