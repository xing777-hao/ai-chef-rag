import {
  CheckCircle2,
  ChefHat,
  Clock3,
  ExternalLink,
  Users,
} from "lucide-react";

import { RecipeOption, SourceReference } from "@/types/chat";


interface RecipeCardProps {
  recipe: RecipeOption;
  sources: SourceReference[];
  index: number;
}


export function RecipeCard({ recipe, sources, index }: RecipeCardProps) {
  const sourceById = new Map(sources.map((source) => [source.id, source]));
  const recipeSources = recipe.source_ids
    .map((sourceId) => sourceById.get(sourceId))
    .filter((source): source is SourceReference => Boolean(source));

  return (
    <article className="overflow-hidden rounded-lg border border-zinc-200 bg-white shadow-sm">
      <header className="border-b border-zinc-200 px-4 py-4 sm:px-5">
        <div className="flex items-start gap-3">
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-orange-100 text-sm font-bold text-orange-700">
            {index + 1}
          </span>
          <div className="min-w-0 flex-1">
            <h3 className="text-lg font-semibold text-zinc-950">{recipe.title}</h3>
            <p className="mt-1 text-sm leading-6 text-zinc-600">{recipe.summary}</p>
          </div>
        </div>

        <div className="mt-3 flex flex-wrap gap-x-4 gap-y-2 text-xs text-zinc-600">
          <span className="inline-flex items-center gap-1.5">
            <ChefHat size={14} />
            {recipe.difficulty}
          </span>
          {recipe.cooking_time_minutes && (
            <span className="inline-flex items-center gap-1.5">
              <Clock3 size={14} />
              {recipe.cooking_time_minutes} 分钟
            </span>
          )}
          {recipe.servings && (
            <span className="inline-flex items-center gap-1.5">
              <Users size={14} />
              {recipe.servings} 人份
            </span>
          )}
        </div>
      </header>

      <div className="grid gap-5 px-4 py-4 sm:px-5 lg:grid-cols-[minmax(180px,0.8fr)_minmax(0,1.5fr)]">
        <section>
          <h4 className="section-label">准备食材</h4>
          <dl className="mt-2 divide-y divide-zinc-100 text-sm">
            {recipe.ingredients.map((ingredient, ingredientIndex) => (
              <div
                key={ingredient.name + ingredientIndex}
                className="flex justify-between gap-3 py-2"
              >
                <dt className="text-zinc-700">{ingredient.name}</dt>
                <dd className="text-right text-zinc-500">
                  {ingredient.amount || "适量"}
                </dd>
              </div>
            ))}
          </dl>

          {recipe.match_reasons.length > 0 && (
            <div className="mt-4">
              <h4 className="section-label">推荐依据</h4>
              <ul className="mt-2 space-y-2 text-sm text-zinc-600">
                {recipe.match_reasons.map((reason) => (
                  <li key={reason} className="flex gap-2">
                    <CheckCircle2
                      size={15}
                      className="mt-0.5 shrink-0 text-emerald-600"
                    />
                    <span>{reason}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </section>

        <section>
          <h4 className="section-label">制作步骤</h4>
          <ol className="mt-3 space-y-4">
            {recipe.steps.map((step) => (
              <li key={step.order} className="grid grid-cols-[24px_minmax(0,1fr)] gap-3">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-zinc-900 text-xs font-semibold text-white">
                  {step.order}
                </span>
                <div>
                  <p className="text-sm leading-6 text-zinc-700">
                    {step.instruction}
                  </p>
                  {step.duration_minutes && (
                    <p className="mt-1 text-xs text-zinc-500">
                      约 {step.duration_minutes} 分钟
                    </p>
                  )}
                </div>
              </li>
            ))}
          </ol>
        </section>
      </div>

      {recipeSources.length > 0 && (
        <footer className="flex flex-wrap items-center gap-2 border-t border-zinc-200 bg-zinc-50 px-4 py-3 sm:px-5">
          <span className="text-xs text-zinc-500">依据</span>
          {recipeSources.map((source) =>
            source.source_type === "web" ? (
              <a
                key={source.id}
                href={source.reference}
                target="_blank"
                rel="noreferrer"
                className="source-badge source-badge-web"
              >
                {source.title}
                <ExternalLink size={11} />
              </a>
            ) : (
              <span key={source.id} className="source-badge source-badge-local">
                本地 · {source.title}
              </span>
            ),
          )}
        </footer>
      )}
    </article>
  );
}
