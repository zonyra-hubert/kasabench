import Leaderboard from "@/components/Leaderboard";
import { averagePenalty, CATEGORIES, ITEMS, RESULTS } from "@/lib/data";

export default function Home() {
  const { models, demo } = RESULTS;
  const penalty = averagePenalty(models);
  const sample = ITEMS.find((i) => i.id === "mkt-0001") ?? ITEMS[0];

  return (
    <main>
      {demo && (
        <div className="border-y border-ember/40 bg-ember-soft">
          <p className="mx-auto max-w-6xl px-6 py-2.5 text-sm text-ink">
            <span className="num mr-2 rounded bg-ember px-1.5 py-0.5 text-[11px] uppercase tracking-wider text-paper">
              Demo data
            </span>
            Scores below are illustrative placeholders for the interface. Real results land after the first full
            evaluation run.
          </p>
        </div>
      )}

      {/* Hero */}
      <section className="mx-auto grid max-w-6xl gap-12 px-6 pt-16 pb-20 md:grid-cols-[1.6fr_1fr] md:pt-24">
        <div className="rise">
          <p className="num mb-6 text-xs uppercase tracking-[0.2em] text-ink-3">
            An open benchmark · Twi · Ewe · Ga · Ghanaian English
          </p>
          <h1 className="text-[clamp(3rem,8vw,6.5rem)] font-semibold leading-[0.92] tracking-[-0.04em]">
            How well does AI speak{" "}
            <span className="font-serif font-normal italic tracking-[-0.02em] text-ember">Ghana?</span>
          </h1>
          <p className="mt-8 max-w-xl text-lg leading-relaxed text-ink-2">
            KasaBench tests frontier models on questions written by Ghanaians, about Ghanaian life — market maths in
            cedis, mobile money scams, festivals, proverbs — asked in English, in Twi, and the way people actually text:
            both at once.
          </p>
        </div>

        <aside className="rise flex flex-col justify-end border-l border-ink pl-8 [animation-delay:150ms]">
          <p className="num text-xs uppercase tracking-[0.2em] text-ink-3">Average code-switch penalty</p>
          <p className="mt-3 text-[clamp(4rem,9vw,7.5rem)] font-semibold leading-none tracking-[-0.05em] text-ember tabular-nums">
            {penalty === null ? "—" : `−${penalty.toFixed(0)}`}
          </p>
          <p className="mt-3 max-w-xs text-sm leading-relaxed text-ink-2">
            Points lost, on average, when the same question switches from English to Twi–English mix.
          </p>
        </aside>
      </section>

      {/* Leaderboard */}
      <section id="leaderboard" className="mx-auto max-w-6xl scroll-mt-8 px-6">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <h2 className="text-3xl font-semibold tracking-tight md:text-4xl">Leaderboard</h2>
          <p className="num text-xs text-ink-3">
            {models.length} models · {RESULTS.run.items} items × 3 variants · click a row for categories · bar whisker =
            95% CI
          </p>
        </div>
        <Leaderboard models={models} />
      </section>

      {/* Heatmap */}
      <section className="mx-auto mt-28 max-w-6xl px-6">
        <div className="mb-8 grid gap-4 md:grid-cols-[1fr_1.2fr] md:items-end">
          <h2 className="text-3xl font-semibold tracking-tight md:text-4xl">
            Where models <span className="font-serif font-normal italic">break</span>
          </h2>
          <p className="text-ink-2">
            Score by task category. Deeper ink means a higher score; pale cells show where everyday Ghanaian use still
            trips models up.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] table-fixed border-collapse">
            <colgroup><col className="w-28" />{CATEGORIES.map((c) => <col key={c.key} />)}</colgroup>
            <thead>
              <tr>
                <th />
                {CATEGORIES.map((c) => (
                  <th
                    key={c.key}
                    scope="col"
                    className="num pb-3 text-left text-[11px] font-normal uppercase tracking-[0.12em] text-ink-3"
                  >
                    {c.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {models.map((m) => (
                <tr key={m.model}>
                  <th scope="row" className="py-1 pr-4 text-left text-sm font-medium whitespace-nowrap">
                    {m.model}
                  </th>
                  {CATEGORIES.map((c) => {
                    const v = m.categories[c.key];
                    const dark = (v ?? 0) >= 60;
                    return (
                      <td key={c.key} className="p-0.5">
                        <div
                          className={`num flex h-12 items-center px-3 text-sm ${dark ? "text-paper" : "text-ink"}`}
                          style={{ backgroundColor: `rgb(20 19 17 / ${v === null ? 0.04 : 0.06 + (v / 100) * 0.9})` }}
                        >
                          {v === null ? "—" : v.toFixed(0)}
                        </div>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* One question, three ways */}
      <section className="mx-auto mt-28 max-w-6xl px-6">
        <h2 className="max-w-2xl text-3xl font-semibold tracking-tight md:text-4xl">
          One question, <span className="font-serif font-normal italic">three ways</span>
        </h2>
        <p className="mt-4 max-w-2xl text-ink-2">
          Every item is asked in Ghanaian English, in a Ghanaian language, and code-switched. The gap between the first
          and the last is the number that matters.
        </p>
        <div className="mt-10 grid gap-px overflow-hidden rounded-2xl border border-ink bg-ink md:grid-cols-3">
          {(["en", "l1", "mix"] as const).map((v, i) => {
            const text = sample.variants[v];
            const labels = ["EN · Ghanaian English", "L1 · Twi", "MIX · Twi + English"];
            return (
              <div key={v} className={`flex min-h-56 flex-col justify-between p-7 ${i === 2 ? "bg-ink text-paper" : "bg-paper"}`}>
                <p className={`num text-[11px] uppercase tracking-[0.16em] ${i === 2 ? "text-gold" : "text-ink-3"}`}>
                  {labels[i]}
                </p>
                {text ? (
                  <p className="mt-6 text-xl leading-snug tracking-tight">{text}</p>
                ) : (
                  <p className={`mt-6 font-serif text-2xl italic ${i === 2 ? "text-paper/60" : "text-ink-3"}`}>
                    Being written by a native speaker. Never machine-translated.
                  </p>
                )}
                <p className={`num mt-6 text-xs ${i === 2 ? "text-paper/50" : "text-ink-3"}`}>
                  {sample.id} · gold: {String(sample.gold)}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Method */}
      <section id="method" className="mx-auto mt-28 max-w-6xl scroll-mt-8 px-6">
        <h2 className="text-3xl font-semibold tracking-tight md:text-4xl">
          Humans set the truth. <span className="font-serif font-normal italic">AI does the volume.</span>
        </h2>
        <ol className="mt-10 grid gap-10 border-t border-ink pt-10 md:grid-cols-4">
          {[
            ["Seed", "Native speakers hand-write seed questions in six everyday categories."],
            ["Expand", "Models draft more items in the style of the seeds; automatic filters drop duplicates and ambiguity."],
            ["Localise", "Native reviewers write the Twi and code-switched versions by hand, then two reviewers agree on every answer."],
            ["Score", "Maths and choices are graded by code. Open answers go to a judge model whose agreement with native speakers is published."],
          ].map(([title, body], i) => (
            <li key={title}>
              <p className="num text-sm text-ember">0{i + 1}</p>
              <p className="mt-2 text-xl font-medium tracking-tight">{title}</p>
              <p className="mt-2 text-sm leading-relaxed text-ink-2">{body}</p>
            </li>
          ))}
        </ol>
      </section>
    </main>
  );
}
