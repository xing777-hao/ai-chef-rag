import { Database, ExternalLink, FileText, Globe2 } from "lucide-react";

import { SourceReference } from "@/types/chat";


interface SourceListProps {
  sources: SourceReference[];
}


export function SourceList({ sources }: SourceListProps) {
  if (sources.length === 0) return null;

  return (
    <details className="mt-4 border-t border-zinc-200 pt-3">
      <summary className="cursor-pointer select-none text-sm font-medium text-zinc-700">
        查看信息来源（{sources.length}）
      </summary>
      <div className="mt-3 space-y-2">
        {sources.map((source) => {
          const isWeb = source.source_type === "web";
          const SourceIcon = isWeb ? Globe2 : Database;
          const content = (
            <>
              <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-zinc-100 text-zinc-600">
                <SourceIcon size={14} />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block truncate text-sm font-medium text-zinc-800">
                  {source.title}
                </span>
                <span className="block truncate text-xs text-zinc-500">
                  {isWeb ? source.reference : "本地知识库/" + source.reference}
                </span>
              </span>
              {source.relevance != null && (
                <span className="shrink-0 text-xs tabular-nums text-zinc-500">
                  {Math.round(source.relevance * 100)}%
                </span>
              )}
              {isWeb ? <ExternalLink size={14} /> : <FileText size={14} />}
            </>
          );

          return isWeb ? (
            <a
              key={source.id}
              href={source.reference}
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-3 rounded-md border border-zinc-200 px-3 py-2 transition-colors hover:border-blue-300 hover:bg-blue-50"
            >
              {content}
            </a>
          ) : (
            <div
              key={source.id}
              className="flex items-center gap-3 rounded-md border border-zinc-200 px-3 py-2"
            >
              {content}
            </div>
          );
        })}
      </div>
    </details>
  );
}
