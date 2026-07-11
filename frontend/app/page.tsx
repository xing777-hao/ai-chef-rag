"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { AppHeader } from "@/components/AppHeader";
import { ChatInput } from "@/components/ChatInput";
import { ChatMessage } from "@/components/ChatMessage";
import { ConversationSidebar } from "@/components/ConversationSidebar";
import { EmptyState } from "@/components/EmptyState";
import { IngredientReview } from "@/components/IngredientReview";
import { RetrievalStatus } from "@/components/RetrievalStatus";
import {
  deleteConversationThread,
  detectIngredients,
  getChatHistory,
  getConversationThreads,
  getSystemStatus,
  streamChat,
  uploadImageToOss,
} from "@/lib/api";
import { generateUUID } from "@/lib/utils";
import {
  ConversationThread,
  CookingPreferences,
  IngredientDetection,
  Message,
  RetrievalStage,
  SourceReference,
  StreamEvent,
} from "@/types/chat";


interface PendingReview {
  detection: IngredientDetection;
  imageUrl: string;
  prompt: string;
}


const defaultPreferences: CookingPreferences = {
  maxMinutes: null,
  servings: 2,
  tags: [],
};


function promptWithPreferences(
  prompt: string,
  preferences: CookingPreferences,
): string {
  const constraints: string[] = [];
  if (preferences.maxMinutes) {
    constraints.push("不超过 " + preferences.maxMinutes + " 分钟");
  }
  if (preferences.servings) {
    constraints.push(preferences.servings + " 人份");
  }
  constraints.push(...preferences.tags);

  const basePrompt = prompt.trim() || "请根据这些食材推荐合适的菜谱。";
  return constraints.length > 0
    ? basePrompt + "\n烹饪偏好：" + constraints.join("、")
    : basePrompt;
}


export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [threads, setThreads] = useState<ConversationThread[]>([]);
  const [threadId, setThreadId] = useState("");
  const [processing, setProcessing] = useState(false);
  const [pendingReview, setPendingReview] = useState<PendingReview | null>(null);
  const [activeStatus, setActiveStatus] = useState<{
    stage: RetrievalStage;
    label: string;
  } | null>(null);
  const [activeSources, setActiveSources] = useState<SourceReference[]>([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [ragReady, setRagReady] = useState<boolean | null>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const addMessage = useCallback(
    (message: Omit<Message, "id" | "timestamp">): string => {
      const id = generateUUID();
      setMessages((current) => [
        ...current,
        { ...message, id, timestamp: Date.now() },
      ]);
      return id;
    },
    [],
  );

  const updateMessage = useCallback(
    (id: string, update: Partial<Message>) => {
      setMessages((current) =>
        current.map((message) =>
          message.id === id ? { ...message, ...update } : message,
        ),
      );
    },
    [],
  );

  const refreshThreads = useCallback(async () => {
    try {
      setThreads(await getConversationThreads());
    } catch (error) {
      console.error("获取会话列表失败", error);
    }
  }, []);

  const loadThread = useCallback(async (selectedThreadId: string) => {
    setPendingReview(null);
    setActiveStatus(null);
    setActiveSources([]);
    setThreadId(selectedThreadId);
    localStorage.setItem("thread_id", selectedThreadId);
    try {
      setMessages(await getChatHistory(selectedThreadId));
    } catch (error) {
      console.error("加载会话失败", error);
      setMessages([]);
    }
  }, []);

  useEffect(() => {
    let cancelled = false;

    const initialize = async () => {
      const savedThreadId = localStorage.getItem("thread_id") || generateUUID();
      localStorage.setItem("thread_id", savedThreadId);
      if (cancelled) return;
      setThreadId(savedThreadId);

      try {
        const [availableThreads, systemStatus] = await Promise.all([
          getConversationThreads(),
          getSystemStatus(),
        ]);
        if (cancelled) return;
        setThreads(availableThreads);
        setRagReady(systemStatus.rag_ready);
        if (availableThreads.some((thread) => thread.thread_id === savedThreadId)) {
          setMessages(await getChatHistory(savedThreadId));
        }
      } catch (error) {
        console.error("初始化会话失败", error);
      }
    };

    void initialize();
    return () => {
      cancelled = true;
      abortControllerRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    const container = scrollContainerRef.current;
    if (!container) return;
    container.scrollTo({ top: container.scrollHeight, behavior: "smooth" });
  }, [messages, pendingReview, activeStatus]);

  const startNewChat = useCallback(() => {
    abortControllerRef.current?.abort();
    const newThreadId = generateUUID();
    localStorage.setItem("thread_id", newThreadId);
    setThreadId(newThreadId);
    setMessages([]);
    setPendingReview(null);
    setActiveStatus(null);
    setActiveSources([]);
    setProcessing(false);
    setSidebarOpen(false);
  }, []);

  const selectThread = useCallback(
    (selectedThreadId: string) => {
      if (selectedThreadId === threadId) return;
      abortControllerRef.current?.abort();
      setProcessing(false);
      void loadThread(selectedThreadId);
    },
    [loadThread, threadId],
  );

  const deleteThread = useCallback(
    async (selectedThreadId: string) => {
      const thread = threads.find((item) => item.thread_id === selectedThreadId);
      if (!window.confirm("删除会话“" + (thread?.title || "未命名") + "”？")) {
        return;
      }
      try {
        await deleteConversationThread(selectedThreadId);
        if (selectedThreadId === threadId) {
          startNewChat();
        }
        await refreshThreads();
      } catch (error) {
        console.error("删除会话失败", error);
      }
    },
    [refreshThreads, startNewChat, threadId, threads],
  );

  const runRecommendation = useCallback(
    async (
      prompt: string,
      options?: {
        imageUrl?: string;
        confirmedIngredients?: string[];
      },
    ) => {
      if (!threadId) return;

      const assistantId = addMessage({
        role: "assistant",
        content: "",
        loading: true,
      });
      const controller = new AbortController();
      abortControllerRef.current = controller;
      setProcessing(true);
      setActiveSources([]);
      setActiveStatus({ stage: "analyzing", label: "正在分析你的需求" });

      let receivedResult = false;
      let receivedError = false;

      const onEvent = (event: StreamEvent) => {
        if (event.type === "status") {
          setActiveStatus({ stage: event.stage, label: event.label });
        } else if (event.type === "sources") {
          setActiveSources(event.items);
        } else if (event.type === "result") {
          receivedResult = true;
          setActiveSources(event.data.sources);
          updateMessage(assistantId, {
            content: event.data.summary,
            result: event.data,
            loading: false,
          });
        } else if (event.type === "error") {
          receivedError = true;
          updateMessage(assistantId, {
            content: event.message,
            loading: false,
            error: true,
          });
        }
      };

      try {
        await streamChat(
          {
            message: prompt,
            imageUrl: options?.imageUrl,
            threadId,
            confirmedIngredients: options?.confirmedIngredients,
          },
          onEvent,
          controller.signal,
        );

        if (!receivedResult && !receivedError) {
          updateMessage(assistantId, {
            content: "服务器没有返回完整菜谱，请重试。",
            loading: false,
            error: true,
          });
        }
      } catch (error) {
        const aborted = error instanceof DOMException && error.name === "AbortError";
        updateMessage(assistantId, {
          content: aborted
            ? "已停止本次生成。"
            : error instanceof Error
              ? error.message
              : "菜谱生成失败。",
          loading: false,
          error: !aborted,
        });
      } finally {
        if (abortControllerRef.current === controller) {
          abortControllerRef.current = null;
        }
        setProcessing(false);
        setActiveStatus(null);
        setActiveSources([]);
        await refreshThreads();
      }
    },
    [addMessage, refreshThreads, threadId, updateMessage],
  );

  const handleSend = useCallback(
    async (
      text: string,
      file: File | undefined,
      preferences: CookingPreferences,
    ) => {
      if (processing || pendingReview) return;
      const prompt = promptWithPreferences(text, preferences);

      if (!file) {
        addMessage({ role: "user", content: prompt });
        await runRecommendation(prompt);
        return;
      }

      setProcessing(true);
      setActiveStatus({ stage: "uploading", label: "正在上传食材图片" });
      try {
        const imageUrl = await uploadImageToOss(file);
        setActiveStatus({ stage: "identifying", label: "正在识别图片中的食材" });
        const detection = await detectIngredients(imageUrl, text);
        setPendingReview({ detection, imageUrl, prompt });
      } catch (error) {
        addMessage({
          role: "assistant",
          content: error instanceof Error ? error.message : "图片处理失败。",
          error: true,
        });
      } finally {
        setProcessing(false);
        setActiveStatus(null);
      }
    },
    [addMessage, pendingReview, processing, runRecommendation],
  );

  const confirmIngredients = useCallback(
    async (ingredients: string[]) => {
      if (!pendingReview) return;
      const review = pendingReview;
      setPendingReview(null);
      addMessage({
        role: "user",
        content:
          review.prompt + "\n已确认食材：" + ingredients.join("、"),
        imageUrl: review.imageUrl,
      });
      await runRecommendation(review.prompt, {
        imageUrl: review.imageUrl,
        confirmedIngredients: ingredients,
      });
    },
    [addMessage, pendingReview, runRecommendation],
  );

  const stopGeneration = useCallback(() => {
    abortControllerRef.current?.abort();
  }, []);

  const currentTitle = useMemo(
    () =>
      threads.find((thread) => thread.thread_id === threadId)?.title || "新会话",
    [threadId, threads],
  );

  return (
    <div className="flex h-dvh overflow-hidden bg-zinc-100 text-zinc-900">
      <ConversationSidebar
        threads={threads}
        currentThreadId={threadId}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        onNew={startNewChat}
        onSelect={selectThread}
        onDelete={(id) => void deleteThread(id)}
      />

      <div className="grid min-w-0 flex-1 grid-rows-[64px_minmax(0,1fr)_auto]">
        <AppHeader
          title={currentTitle}
          ragReady={ragReady}
          onOpenSidebar={() => setSidebarOpen(true)}
          onNew={startNewChat}
        />

        <main
          ref={scrollContainerRef}
          className="min-h-0 overflow-y-auto bg-zinc-50"
        >
          <div className="mx-auto min-h-full w-full max-w-5xl px-3 py-5 sm:px-6 sm:py-7">
            {messages.length === 0 && !pendingReview ? (
              <EmptyState
                onPrompt={(prompt) =>
                  void handleSend(prompt, undefined, defaultPreferences)
                }
              />
            ) : (
              <div className="space-y-6">
                {messages.map((message) => (
                  <ChatMessage key={message.id} message={message} />
                ))}
              </div>
            )}

            {pendingReview && (
              <div className="mt-6">
                <IngredientReview
                  detection={pendingReview.detection}
                  imageUrl={pendingReview.imageUrl}
                  onConfirm={(ingredients) => void confirmIngredients(ingredients)}
                  onCancel={() => {
                    setPendingReview(null);
                    setActiveSources([]);
                  }}
                />
              </div>
            )}
          </div>
        </main>

        <footer className="border-t border-zinc-200 bg-white">
          {activeStatus && (
            <RetrievalStatus
              stage={activeStatus.stage}
              label={activeStatus.label}
              sources={activeSources}
            />
          )}
          <ChatInput
            onSend={(text, file, preferences) =>
              void handleSend(text, file, preferences)
            }
            disabled={processing || Boolean(pendingReview) || !threadId}
            onStop={
              processing &&
              activeStatus?.stage !== "uploading" &&
              activeStatus?.stage !== "identifying"
                ? stopGeneration
                : undefined
            }
          />
        </footer>
      </div>
    </div>
  );
}
