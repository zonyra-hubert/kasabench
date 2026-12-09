"use client";

import { useMemo, useState } from "react";
import { CATEGORIES, type Category, type Item } from "@/lib/data";

const STATUS_STYLE: Record<Item["status"], string> = {
  draft: "border-ink-3 text-ink-3",
  localised: "border-gold text-gold",
  validated: "border-leaf text-leaf",
};

export default function ItemExplorer({ items }: { items: Item[] }) {
  const [cat, setCat] = useState<Category | "all">("all");
  const [query, setQuery] = useState("");
  const [reveal, setReveal] = useState<Record<string, boolean>>({});

  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return items.filter(
      (it) =>
        (cat === "all" || it.category === cat) &&
        (!q || it.id.includes(q) || (it.variants.en ?? "").toLowerCase().includes(q)),
    );
  }, [items, cat, query]);

  const count = (c: Category) => items.filter((i) => i.category === c).length;

  return (
    <div>
      <div className="flex flex-col gap-4 border-b border-ink pb-6 md:flex-row md:items-center md:justify-between">
        <div className="flex flex-wrap gap-2">
          <Chip active={cat === "all"} onClick={() => setCat("all")} label="All" n={items.length} />
          {CATEGORIES.map((c) => (
            <Chip key={c.key} active={cat === c.key} onClick={() => setCat(c.key)} label={c.label} n={count(c.key)} />
          ))}
        </div>
        <label className="relative block">
          <span className="sr-only">Search items</span>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search questions or IDs"
            className="w-full rounded-full border border-rule bg-paper px-4 py-2 text-sm outline-none placeholder:text-ink-3 focus:border-ink md:w-64"
          />
        </label>
      </div>

      <p className="num mt-4 text-xs text-ink-3">{shown.length} items</p>

      <ul className="mt-4 grid gap-4 md:grid-cols-2">
        {shown.map((it) => (
          <li key={it.id} className="flex flex-col rounded-2xl border border-rule bg-paper p-6 transition-colors hover:border-ink">
            <div className="flex items-center justify-between gap-3">
              <span className="num text-xs text-ink-3">
                {it.id} · {CATEGORIES.find((c) => c.key === it.category)?.label} · {it.language}
              </span>
              <span className={`num rounded-full border px-2 py-0.5 text-[10px] uppercase tracking-wider ${STATUS_STYLE[it.status]}`}>
                {it.status}
              </span>
            </div>
            <p className="mt-4 text-lg leading-snug tracking-tight">{it.variants.en}</p>
            {it.options && (
              <ul className="mt-4 space-y-1.5 text-sm text-ink-2">
                {Object.entries(it.options).map(([k, v]) => (
                  <li
                    key={k}
                    className={reveal[it.id] && k === it.gold ? "font-medium text-leaf" : undefined}
                  >
                    <span className="num mr-2 text-ink-3">{k}</span>
                    {v}
                  </li>
                ))}
              </ul>
            )}
            <div className="mt-auto flex items-center justify-between gap-4 pt-5">
              <span className="num text-[11px] text-ink-3">
                {it.variants.l1 ? "L1 ✓" : "L1 pending"} · {it.variants.mix ? "MIX ✓" : "MIX pending"}
                {it.time_sensitive ? " · time-sensitive" : ""}
              </span>
              <button
                onClick={() => setReveal({ ...reveal, [it.id]: !reveal[it.id] })}
                className="num shrink-0 text-xs text-ink underline decoration-rule underline-offset-4 hover:decoration-ember"
              >
                {reveal[it.id] ? "Hide answer" : "Show answer"}
              </button>
            </div>
            {reveal[it.id] && it.answer_type !== "mcq" && (
              <p className="mt-3 rounded-xl bg-paper-2 p-3 text-sm text-ink-2">
                <span className="num mr-2 text-ink-3">gold</span>
                {String(it.gold)}
              </p>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Chip({ active, onClick, label, n }: { active: boolean; onClick: () => void; label: string; n: number }) {
  return (
    <button
      onClick={onClick}
      aria-pressed={active}
      className={`rounded-full border px-3.5 py-1.5 text-sm transition-colors ${
        active ? "border-ink bg-ink text-paper" : "border-rule text-ink-2 hover:border-ink hover:text-ink"
      }`}
    >
      {label} <span className={`num text-[11px] ${active ? "text-paper/60" : "text-ink-3"}`}>{n}</span>
    </button>
  );
}
