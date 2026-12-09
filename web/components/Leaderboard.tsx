"use client";

import { useMemo, useState } from "react";
import type { ModelResult, Variant } from "@/lib/data";

type SortKey = "overall" | Variant | "penalty";

const COLS: { key: SortKey; label: string; hint: string }[] = [
  { key: "en", label: "EN", hint: "Ghanaian English" },
  { key: "l1", label: "L1", hint: "Pure Twi / Ewe / Ga" },
  { key: "mix", label: "MIX", hint: "Code-switched, as people text" },
  { key: "penalty", label: "Penalty", hint: "EN minus MIX, in points" },
];

function value(m: ModelResult, k: SortKey): number {
  if (k === "overall") return m.overall ?? -1;
  if (k === "penalty") return m.code_switch_penalty ?? -1;
  return m.variants[k] ?? -1;
}

const fmt = (v: number | null) => (v === null ? "—" : v.toFixed(1));

export default function Leaderboard({ models }: { models: ModelResult[] }) {
  const [sort, setSort] = useState<SortKey>("overall");
  const [open, setOpen] = useState<string | null>(null);
  const rows = useMemo(() => [...models].sort((a, b) => value(b, sort) - value(a, sort)), [models, sort]);
  const maxPenalty = Math.max(1, ...models.map((m) => m.code_switch_penalty ?? 0));

  const header = (k: SortKey, label: string, hint: string, extra = "") => (
    <th scope="col" className={`py-3 font-normal ${extra}`}>
      <button
        onClick={() => setSort(k)}
        title={hint}
        className={`num text-[11px] uppercase tracking-[0.14em] transition-colors ${
          sort === k ? "text-ember" : "text-ink-3 hover:text-ink"
        }`}
        aria-pressed={sort === k}
      >
        {label}
        {sort === k ? " ↓" : ""}
      </button>
    </th>
  );

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[760px] border-collapse text-left">
        <thead className="border-b border-ink">
          <tr>
            <th scope="col" className="num w-12 py-3 text-[11px] font-normal uppercase tracking-[0.14em] text-ink-3">#</th>
            <th scope="col" className="num py-3 text-[11px] font-normal uppercase tracking-[0.14em] text-ink-3">Model</th>
            {header("overall", "Overall", "Mean across all variants", "w-[34%]")}
            {COLS.map((c) => header(c.key, c.label, c.hint, "text-right"))}
          </tr>
        </thead>
        <tbody>
          {rows.map((m, i) => (
            <Row
              key={m.model}
              m={m}
              rank={i + 1}
              maxPenalty={maxPenalty}
              open={open === m.model}
              onToggle={() => setOpen(open === m.model ? null : m.model)}
            />
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Row({
  m, rank, maxPenalty, open, onToggle,
}: { m: ModelResult; rank: number; maxPenalty: number; open: boolean; onToggle: () => void }) {
  const overall = m.overall ?? 0;
  return (
    <>
      <tr
        onClick={onToggle}
        className="group cursor-pointer border-b border-rule transition-colors hover:bg-paper-2"
        aria-expanded={open}
      >
        <td className="num py-5 text-sm text-ink-3">{String(rank).padStart(2, "0")}</td>
        <td className="py-5 pr-4">
          <span className="text-lg font-medium tracking-tight">{m.model}</span>
          <span className="num ml-2 text-[11px] text-ink-3 opacity-0 transition-opacity group-hover:opacity-100">
            {open ? "close" : "details"}
          </span>
        </td>
        <td className="py-5 pr-8">
          <div className="flex items-center gap-4">
            <span className="num w-12 text-xl font-medium">{fmt(m.overall)}</span>
            <div className="relative h-2.5 flex-1 rounded-full bg-paper-2" aria-hidden>
              <div className="bar-grow absolute inset-y-0 left-0 rounded-full bg-ink" style={{ width: `${overall}%` }} />
              {m.ci95 && (
                <div
                  className="absolute top-1/2 h-px -translate-y-1/2 bg-ember"
                  style={{ left: `${m.ci95[0]}%`, width: `${m.ci95[1] - m.ci95[0]}%` }}
                  title={`95% CI ${m.ci95[0]}–${m.ci95[1]}`}
                />
              )}
            </div>
          </div>
        </td>
        <td className="num py-5 text-right">{fmt(m.variants.en)}</td>
        <td className="num py-5 text-right text-ink-2">{fmt(m.variants.l1)}</td>
        <td className="num py-5 text-right text-ink-2">{fmt(m.variants.mix)}</td>
        <td className="py-5 text-right">
          {m.code_switch_penalty === null ? (
            <span className="num text-ink-3">—</span>
          ) : (
            <span className="inline-flex items-center justify-end gap-2">
              <span
                className="bar-grow inline-block h-1.5 rounded-full bg-ember"
                style={{ width: `${(m.code_switch_penalty / maxPenalty) * 48}px` }}
                aria-hidden
              />
              <span className="num font-medium text-ember">−{m.code_switch_penalty.toFixed(1)}</span>
            </span>
          )}
        </td>
      </tr>
      {open && (
        <tr className="border-b border-rule bg-paper-2">
          <td />
          <td colSpan={6} className="py-6 pr-6">
            <CategoryStrip m={m} />
          </td>
        </tr>
      )}
    </>
  );
}

const CAT_LABELS: Record<string, string> = {
  market_maths: "Market maths",
  money_momo: "Money & MoMo",
  civic_rules: "Civic & rules",
  local_knowledge: "Local knowledge",
  understanding: "Understanding",
  generation: "Generation",
};

function CategoryStrip({ m }: { m: ModelResult }) {
  return (
    <div className="grid grid-cols-2 gap-x-8 gap-y-4 md:grid-cols-3">
      {Object.entries(m.categories).map(([k, v]) => (
        <div key={k}>
          <div className="flex items-baseline justify-between text-sm">
            <span className="text-ink-2">{CAT_LABELS[k] ?? k}</span>
            <span className="num">{v === null ? "—" : v.toFixed(0)}</span>
          </div>
          <div className="mt-1.5 h-1 rounded-full bg-rule">
            <div className="bar-grow h-1 rounded-full bg-ink" style={{ width: `${v ?? 0}%` }} />
          </div>
        </div>
      ))}
    </div>
  );
}
