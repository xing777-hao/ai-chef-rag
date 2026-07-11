"use client";

import {
  ChangeEvent,
  KeyboardEvent,
  useMemo,
  useState,
} from "react";
import { Check, Plus, ShieldAlert, Trash2, X } from "lucide-react";

import { IngredientDetection } from "@/types/chat";


interface IngredientReviewProps {
  detection: IngredientDetection;
  imageUrl: string;
  onConfirm: (ingredients: string[]) => void;
  onCancel: () => void;
}


const confidenceLabel = {
  high: "清晰",
  medium: "需确认",
  low: "不确定",
};


export function IngredientReview({
  detection,
  imageUrl,
  onConfirm,
  onCancel,
}: IngredientReviewProps) {
  const [ingredients, setIngredients] = useState<string[]>(() =>
    detection.ingredients.map((item) => item.name),
  );
  const [draft, setDraft] = useState("");

  const originalByName = useMemo(
    () => new Map(detection.ingredients.map((item) => [item.name, item])),
    [detection],
  );

  const updateIngredient = (index: number, value: string) => {
    setIngredients((current) =>
      current.map((ingredient, itemIndex) =>
        itemIndex === index ? value : ingredient,
      ),
    );
  };

  const removeIngredient = (index: number) => {
    setIngredients((current) =>
      current.filter((_, itemIndex) => itemIndex !== index),
    );
  };

  const addIngredient = () => {
    const value = draft.trim();
    if (!value || ingredients.includes(value)) return;
    setIngredients((current) => [...current, value]);
    setDraft("");
  };

  const confirmed = ingredients.map((item) => item.trim()).filter(Boolean);

  return (
    <section className="mx-auto w-full max-w-4xl rounded-lg border border-orange-200 bg-white shadow-sm">
      <div className="flex items-center justify-between border-b border-zinc-200 px-4 py-3">
        <div>
          <h2 className="text-sm font-semibold text-zinc-900">确认识别到的食材</h2>
          <p className="mt-0.5 text-xs text-zinc-500">
            确认后的清单将作为 RAG 检索依据
          </p>
        </div>
        <button
          type="button"
          onClick={onCancel}
          className="icon-button"
          title="取消识别"
          aria-label="取消识别"
        >
          <X size={17} />
        </button>
      </div>

      <div className="grid gap-4 p-4 md:grid-cols-[180px_minmax(0,1fr)]">
        <img
          src={imageUrl}
          alt="待确认的食材"
          className="aspect-[4/3] w-full rounded-md border border-zinc-200 object-cover"
        />

        <div className="min-w-0">
          <div className="space-y-2">
            {ingredients.map((ingredient, index) => {
              const original = originalByName.get(ingredient);
              return (
                <div
                  key={index}
                  className="grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-2"
                >
                  <input
                    value={ingredient}
                    onChange={(event: ChangeEvent<HTMLInputElement>) =>
                      updateIngredient(index, event.target.value)
                    }
                    className="control-input h-9"
                    aria-label={"食材 " + (index + 1)}
                  />
                  <span className="min-w-12 text-center text-xs text-zinc-500">
                    {original ? confidenceLabel[original.confidence] : "手动"}
                  </span>
                  <button
                    type="button"
                    onClick={() => removeIngredient(index)}
                    className="icon-button text-zinc-400 hover:text-red-600"
                    title="移除食材"
                    aria-label={"移除 " + ingredient}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              );
            })}
          </div>

          <div className="mt-3 flex gap-2">
            <input
              value={draft}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                setDraft(event.target.value)
              }
              onKeyDown={(event: KeyboardEvent<HTMLInputElement>) => {
                if (event.key === "Enter") {
                  event.preventDefault();
                  addIngredient();
                }
              }}
              placeholder="补充遗漏食材"
              className="control-input h-9 flex-1"
            />
            <button
              type="button"
              onClick={addIngredient}
              className="secondary-button"
              disabled={!draft.trim()}
            >
              <Plus size={15} />
              添加
            </button>
          </div>

          {detection.notes.length > 0 && (
            <div className="mt-3 flex gap-2 rounded-md bg-amber-50 px-3 py-2 text-xs text-amber-900">
              <ShieldAlert size={15} className="mt-0.5 shrink-0" />
              <span>{detection.notes.join("；")}</span>
            </div>
          )}
        </div>
      </div>

      <div className="flex justify-end gap-2 border-t border-zinc-200 px-4 py-3">
        <button type="button" onClick={onCancel} className="secondary-button">
          取消
        </button>
        <button
          type="button"
          onClick={() => onConfirm(confirmed)}
          disabled={confirmed.length === 0}
          className="primary-button"
        >
          <Check size={16} />
          确认并生成
        </button>
      </div>
    </section>
  );
}
