import { AlertTriangle, CheckCircle2 } from "lucide-react";

import { ChefResponse } from "@/types/chat";
import { RecipeCard } from "@/components/RecipeCard";
import { SourceList } from "@/components/SourceList";


interface ChefResponseViewProps {
  response: ChefResponse;
}


export function ChefResponseView({ response }: ChefResponseViewProps) {
  return (
    <div className="min-w-0 flex-1">
      <p className="text-sm leading-6 text-zinc-700">{response.summary}</p>

      {response.identified_ingredients.length > 0 && (
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium text-zinc-500">已采用食材</span>
          {response.identified_ingredients.map((ingredient) => (
            <span key={ingredient} className="ingredient-chip">
              <CheckCircle2 size={12} />
              {ingredient}
            </span>
          ))}
        </div>
      )}

      <div className="mt-4 space-y-4">
        {response.recipes.map((recipe, index) => (
          <RecipeCard
            key={recipe.title + index}
            recipe={recipe}
            sources={response.sources}
            index={index}
          />
        ))}
      </div>

      {response.safety_notes.length > 0 && (
        <div className="mt-4 flex gap-3 rounded-md border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
          <AlertTriangle size={17} className="mt-0.5 shrink-0" />
          <ul className="space-y-1">
            {response.safety_notes.map((note) => (
              <li key={note}>{note}</li>
            ))}
          </ul>
        </div>
      )}

      <SourceList sources={response.sources} />
    </div>
  );
}
