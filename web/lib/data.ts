import results from "@/data/results.json";
import items from "@/data/items.json";

export type Variant = "en" | "l1" | "mix";
export type Category =
  | "market_maths"
  | "money_momo"
  | "civic_rules"
  | "local_knowledge"
  | "understanding"
  | "generation";

export type ModelResult = {
  model: string;
  overall: number | null;
  ci95: [number, number] | null;
  variants: Record<Variant, number | null>;
  code_switch_penalty: number | null;
  categories: Record<Category, number | null>;
  graded: number;
};

export type Results = {
  demo: boolean;
  run: { created: string; models: string[]; judge: string | null; items: number };
  graded_records: number;
  ungraded_records: number;
  models: ModelResult[];
};

export type Item = {
  id: string;
  category: Category;
  language: "twi" | "ewe" | "ga";
  variants: Record<Variant, string | null>;
  answer_type: "numeric" | "mcq" | "open";
  options?: Record<string, string>;
  gold: number | string;
  rubric?: string | null;
  status: "draft" | "localised" | "validated";
  difficulty: "easy" | "medium" | "hard";
  time_sensitive: boolean;
  notes?: string;
};

export const RESULTS = results as Results;
export const ITEMS = items as Item[];

export const CATEGORIES: { key: Category; label: string; short: string }[] = [
  { key: "market_maths", label: "Market maths", short: "Market" },
  { key: "money_momo", label: "Money & MoMo", short: "MoMo" },
  { key: "civic_rules", label: "Civic & rules", short: "Civic" },
  { key: "local_knowledge", label: "Local knowledge", short: "Local" },
  { key: "understanding", label: "Understanding", short: "Understand" },
  { key: "generation", label: "Generation", short: "Write" },
];

export const categoryLabel = (c: Category) => CATEGORIES.find((x) => x.key === c)?.label ?? c;

export function averagePenalty(models: ModelResult[]): number | null {
  const vals = models.map((m) => m.code_switch_penalty).filter((v): v is number => v !== null);
  if (!vals.length) return null;
  return Math.round((vals.reduce((a, b) => a + b, 0) / vals.length) * 10) / 10;
}
