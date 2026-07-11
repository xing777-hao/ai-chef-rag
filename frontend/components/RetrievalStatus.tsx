import {
  ChevronDown,
  Database,
  Globe2,
  LoaderCircle,
  ScanSearch,
  Sparkles,
  Upload,
} from "lucide-react";

import { RetrievalStage, SourceReference } from "@/types/chat";


const stageIcons = {
  uploading: Upload,
  identifying: ScanSearch,
  analyzing: Sparkles,
  retrieving_local: Database,
  searching_web: Globe2,
  composing: Sparkles,
} satisfies Record<RetrievalStage, typeof Upload>;


interface RetrievalStatusProps {
  stage: RetrievalStage;
  label: string;
  sources?: SourceReference[];
}


export function RetrievalStatus({
  stage,
  label,
  sources = [],
}: RetrievalStatusProps) {
  const StageIcon = stageIcons[stage];
  const localCount = sources.filter((source) => source.source_type === "local").length;
  const webCount = sources.filter((source) => source.source_type === "web").length;

  return (
    <div
      role="status"
      aria-live="polite"
      className="mx-auto flex w-full max-w-4xl items-start gap-3 border-y border-zinc-200 bg-zinc-50 px-4 py-3 text-sm text-zinc-700"
    >
      <span className="relative flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-white text-orange-600 shadow-sm ring-1 ring-zinc-200">
        <StageIcon size={16} />
        <LoaderCircle
          size={11}
          className="absolute -bottom-1 -right-1 animate-spin rounded-full bg-white text-zinc-500"
        />
      </span>
      <div className="min-w-0 flex-1 pt-1">
        <span className="font-medium">正在生成菜谱</span>
        <details className="group mt-1">
          <summary className="inline-flex cursor-pointer list-none items-center gap-1 text-xs text-zinc-500 hover:text-zinc-800">
            查看进度
            <ChevronDown
              size={13}
              className="transition-transform group-open:rotate-180"
            />
          </summary>
          <div className="mt-2 border-l-2 border-zinc-200 pl-3 text-xs leading-5 text-zinc-600">
            <p>{label}</p>
            {(localCount > 0 || webCount > 0) && (
              <p className="text-zinc-500">
                {localCount > 0 && "本地资料 " + localCount}
                {localCount > 0 && webCount > 0 && " · "}
                {webCount > 0 && "网页资料 " + webCount}
              </p>
            )}
          </div>
        </details>
      </div>
    </div>
  );
}
