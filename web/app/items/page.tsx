import type { Metadata } from "next";
import ItemExplorer from "@/components/ItemExplorer";
import { ITEMS } from "@/lib/data";

export const metadata: Metadata = { title: "Items — KasaBench" };

export default function ItemsPage() {
  const validated = ITEMS.filter((i) => i.status === "validated").length;
  return (
    <main className="mx-auto max-w-6xl px-6 pt-16">
      <p className="num text-xs uppercase tracking-[0.2em] text-ink-3">Public split</p>
      <h1 className="mt-4 text-5xl font-semibold tracking-[-0.03em] md:text-7xl">
        The <span className="font-serif font-normal italic">questions</span>
      </h1>
      <p className="mt-6 max-w-2xl text-lg text-ink-2">
        Every public item, with its answer and review status. {validated} of {ITEMS.length} are validated by two native
        reviewers so far; 20% of the final set is held back privately so models cannot train on it.
      </p>
      <div className="mt-12">
        <ItemExplorer items={ITEMS} />
      </div>
    </main>
  );
}
