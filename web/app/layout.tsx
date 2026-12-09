import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "KasaBench — How well does AI speak Ghana?",
  description:
    "An open benchmark of native-written, everyday, code-switched Ghanaian language tasks for frontier AI models.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        <div className="band h-1.5 w-full" aria-hidden />
        <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <Link href="/" className="group flex items-baseline gap-2">
            <span className="text-xl font-semibold tracking-tight">KasaBench</span>
            <span className="num text-[11px] text-ink-3 group-hover:text-ember">v0.1</span>
          </Link>
          <nav className="flex items-center gap-4 text-sm text-ink-2 md:gap-6">
            <Link href="/#leaderboard" className="hidden hover:text-ink md:inline">Leaderboard</Link>
            <Link href="/items" className="hover:text-ink">Items</Link>
            <Link href="/#method" className="hidden hover:text-ink md:inline">Method</Link>
            <a
              href="https://github.com/zonyra-hubert/kasabench"
              className="rounded-full border border-ink px-3.5 py-1.5 text-ink transition-colors hover:bg-ink hover:text-paper"
            >
              GitHub
            </a>
          </nav>
        </header>
        {children}
        <footer className="mt-32 border-t border-rule">
          <div className="mx-auto flex max-w-6xl flex-col gap-3 px-6 py-10 text-sm text-ink-2 md:flex-row md:justify-between">
            <p>
              <span className="font-serif text-lg italic text-ink">Kasa</span> — Twi for &ldquo;speak&rdquo;. Built in
              Accra by Hubert Zonyra.
            </p>
            <p className="num text-xs text-ink-3">Open data and code. Every item is reviewed by native speakers before release.</p>
          </div>
        </footer>
      </body>
    </html>
  );
}
