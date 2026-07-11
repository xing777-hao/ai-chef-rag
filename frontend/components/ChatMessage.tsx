import clsx from "clsx";
import { ChefHat, LoaderCircle, UserRound } from "lucide-react";
import type { AnchorHTMLAttributes, ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { ChefResponseView } from "@/components/ChefResponseView";
import { Message } from "@/types/chat";


interface ChatMessageProps {
  message: Message;
}


export function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === "user";

  return (
    <article
      className={clsx(
        "flex w-full gap-3",
        isUser ? "justify-end" : "justify-start",
      )}
    >
      {!isUser && (
        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-orange-600 text-white">
          {message.loading ? (
            <LoaderCircle size={16} className="animate-spin" />
          ) : (
            <ChefHat size={16} />
          )}
        </span>
      )}

      <div
        className={clsx(
          "min-w-0",
          message.result ? "w-full max-w-4xl" : "max-w-[min(78ch,86%)]",
        )}
      >
        {message.result ? (
          <ChefResponseView response={message.result} />
        ) : (
          <div
            className={clsx(
              "rounded-lg px-4 py-3 text-sm leading-6",
              isUser
                ? "bg-zinc-900 text-white"
                : message.error
                  ? "border border-red-200 bg-red-50 text-red-900"
                  : "border border-zinc-200 bg-white text-zinc-800",
            )}
          >
            {message.imageUrl && (
              <img
                src={message.imageUrl}
                alt="用户上传的食材"
                className="mb-3 max-h-72 w-full rounded-md object-cover sm:max-w-md"
              />
            )}
            {message.loading && !message.content ? (
              <span className="text-zinc-500">正在准备菜谱方案…</span>
            ) : isUser ? (
              <p className="whitespace-pre-wrap">{message.content}</p>
            ) : (
              <div className="markdown-content">
                <ReactMarkdown
                  remarkPlugins={[remarkGfm]}
                  components={{
                    a: ({
                      href,
                      children,
                    }: AnchorHTMLAttributes<HTMLAnchorElement>) => (
                      <a
                        href={href}
                        target="_blank"
                        rel="noreferrer"
                        className="text-blue-700 underline underline-offset-2"
                      >
                        {children}
                      </a>
                    ),
                    table: ({ children }: { children?: ReactNode }) => (
                      <div className="max-w-full overflow-x-auto">
                        <table>{children}</table>
                      </div>
                    ),
                  }}
                >
                  {message.content}
                </ReactMarkdown>
              </div>
            )}
          </div>
        )}
      </div>

      {isUser && (
        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-zinc-200 text-zinc-700">
          <UserRound size={16} />
        </span>
      )}
    </article>
  );
}
