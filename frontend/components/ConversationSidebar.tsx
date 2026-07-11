import clsx from "clsx";
import type { MouseEvent } from "react";
import {
  ChefHat,
  MessageSquareText,
  Plus,
  Trash2,
  X,
} from "lucide-react";

import { ConversationThread } from "@/types/chat";


interface ConversationSidebarProps {
  threads: ConversationThread[];
  currentThreadId: string;
  open: boolean;
  onClose: () => void;
  onNew: () => void;
  onSelect: (threadId: string) => void;
  onDelete: (threadId: string) => void;
}


function shortDate(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat("zh-CN", {
    month: "numeric",
    day: "numeric",
  }).format(date);
}


export function ConversationSidebar({
  threads,
  currentThreadId,
  open,
  onClose,
  onNew,
  onSelect,
  onDelete,
}: ConversationSidebarProps) {
  return (
    <>
      {open && (
        <button
          type="button"
          className="fixed inset-0 z-30 bg-black/30 lg:hidden"
          onClick={onClose}
          aria-label="关闭会话栏"
        />
      )}

      <aside
        className={clsx(
          "fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-zinc-200 bg-zinc-950 text-zinc-100 transition-transform lg:relative lg:z-0 lg:translate-x-0",
          open ? "translate-x-0" : "-translate-x-full",
        )}
      >
        <div className="flex h-16 items-center border-b border-zinc-800 px-4">
          <span className="flex h-9 w-9 items-center justify-center rounded-md bg-orange-600 text-white">
            <ChefHat size={19} />
          </span>
          <div className="ml-3 min-w-0 flex-1">
            <p className="truncate text-sm font-semibold">AI 私人厨师</p>
            <p className="text-xs text-zinc-400">RAG 菜谱工作台</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="icon-button-dark lg:hidden"
            title="关闭会话栏"
            aria-label="关闭会话栏"
          >
            <X size={18} />
          </button>
        </div>

        <div className="p-3">
          <button
            type="button"
            onClick={onNew}
            className="flex h-10 w-full items-center justify-center gap-2 rounded-md bg-orange-600 px-3 text-sm font-medium text-white transition-colors hover:bg-orange-500"
          >
            <Plus size={17} />
            新建会话
          </button>
        </div>

        <nav className="min-h-0 flex-1 overflow-y-auto px-2 pb-3" aria-label="历史会话">
          {threads.length === 0 ? (
            <div className="px-3 py-8 text-center text-xs text-zinc-500">
              暂无历史会话
            </div>
          ) : (
            <ul className="space-y-1">
              {threads.map((thread) => {
                const active = thread.thread_id === currentThreadId;
                return (
                  <li key={thread.thread_id} className="group relative">
                    <button
                      type="button"
                      onClick={() => {
                        onSelect(thread.thread_id);
                        onClose();
                      }}
                      className={clsx(
                        "grid w-full grid-cols-[20px_minmax(0,1fr)_auto] items-center gap-2 rounded-md px-3 py-2.5 pr-9 text-left transition-colors",
                        active
                          ? "bg-zinc-800 text-white"
                          : "text-zinc-300 hover:bg-zinc-900",
                      )}
                    >
                      <MessageSquareText size={15} className="text-zinc-500" />
                      <span className="min-w-0">
                        <span className="block truncate text-sm">{thread.title}</span>
                        <span className="mt-0.5 block truncate text-xs text-zinc-500">
                          {thread.last_message || "菜谱会话"}
                        </span>
                      </span>
                      <span className="text-[11px] text-zinc-600">
                        {shortDate(thread.updated_at)}
                      </span>
                    </button>
                    <button
                      type="button"
                      onClick={(event: MouseEvent<HTMLButtonElement>) => {
                        event.stopPropagation();
                        onDelete(thread.thread_id);
                      }}
                      className="absolute right-2 top-1/2 hidden -translate-y-1/2 rounded p-1 text-zinc-500 hover:bg-zinc-700 hover:text-red-300 group-hover:block focus:block"
                      title="删除会话"
                      aria-label={"删除会话 " + thread.title}
                    >
                      <Trash2 size={14} />
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
        </nav>
      </aside>
    </>
  );
}
