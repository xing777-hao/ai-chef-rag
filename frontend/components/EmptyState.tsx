import { Camera, Clock3, Leaf, Refrigerator } from "lucide-react";


interface EmptyStateProps {
  onPrompt: (prompt: string) => void;
}


const prompts = [
  {
    icon: Clock3,
    title: "15 分钟快手菜",
    prompt: "我想做一道 15 分钟内完成的简单家常菜。",
  },
  {
    icon: Leaf,
    title: "清淡少油",
    prompt: "请推荐一道清淡、少油、步骤简单的菜。",
  },
  {
    icon: Refrigerator,
    title: "利用现有食材",
    prompt: "请根据我现有的食材推荐最合适的菜谱。",
  },
];


export function EmptyState({ onPrompt }: EmptyStateProps) {
  return (
    <div className="mx-auto flex min-h-full w-full max-w-3xl flex-col justify-center py-10">
      <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-orange-600 text-white">
        <Camera size={22} />
      </div>
      <h2 className="mt-5 text-2xl font-semibold text-zinc-950">
        看看今天能做什么
      </h2>
      <p className="mt-2 max-w-xl text-sm leading-6 text-zinc-600">
        从现有食材出发，整理一份有依据、能执行的菜谱方案。
      </p>

      <div className="mt-7 grid gap-2 sm:grid-cols-3">
        {prompts.map(({ icon: PromptIcon, title, prompt }) => (
          <button
            key={title}
            type="button"
            onClick={() => onPrompt(prompt)}
            className="flex min-h-20 items-start gap-3 rounded-lg border border-zinc-200 bg-white p-3 text-left transition-colors hover:border-orange-300 hover:bg-orange-50"
          >
            <PromptIcon size={17} className="mt-0.5 shrink-0 text-orange-700" />
            <span className="text-sm font-medium text-zinc-800">{title}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
