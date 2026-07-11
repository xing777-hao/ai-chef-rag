import {
  ConversationThread,
  IngredientDetection,
  Message,
  StreamChatRequest,
  StreamEvent,
} from "@/types/chat";


function getApiBase(): string {
  const configured = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  if (configured) {
    return configured.replace(/\/$/, "");
  }
  if (typeof window !== "undefined" && window.location.port !== "3000") {
    return window.location.origin;
  }
  return "http://localhost:8001";
}


function apiUrl(path: string): string {
  return getApiBase() + path;
}


async function errorMessage(response: Response, fallback: string): Promise<string> {
  try {
    const payload = await response.json();
    return payload.detail || payload.message || fallback;
  } catch {
    return fallback;
  }
}


export async function getOssPresignUrl(
  filename: string,
): Promise<{ uploadUrl: string; accessUrl: string; contentType: string }> {
  const query = new URLSearchParams({ filename });
  const response = await fetch(apiUrl("/api/v1/oss/presign?" + query));
  if (!response.ok) {
    throw new Error(await errorMessage(response, "获取上传地址失败"));
  }
  const data = await response.json();
  return {
    uploadUrl: String(data.uploadUrl).trim().replace(/^["']|["']$/g, ""),
    accessUrl: String(data.accessUrl).trim().replace(/^["']|["']$/g, ""),
    contentType: String(data.contentType),
  };
}


export async function uploadImageToOss(file: File): Promise<string> {
  if (!file.type.startsWith("image/")) {
    throw new Error("请选择 JPG、PNG、WEBP 等图片文件");
  }
  if (file.size > 10 * 1024 * 1024) {
    throw new Error("图片不能超过 10MB");
  }

  const extension = file.name.split(".").pop()?.toLowerCase() || "jpg";
  const randomPart =
    typeof crypto !== "undefined" && "randomUUID" in crypto
      ? crypto.randomUUID()
      : Math.random().toString(36).slice(2);
  const filename = Date.now() + "-" + randomPart + "." + extension;
  const { uploadUrl, accessUrl, contentType } = await getOssPresignUrl(filename);

  const response = await fetch(uploadUrl, {
    method: "PUT",
    body: file,
    headers: { "Content-Type": contentType },
  });
  if (!response.ok) {
    throw new Error("图片上传失败，状态码 " + response.status);
  }
  return accessUrl;
}


export async function detectIngredients(
  imageUrl: string,
  hint = "",
): Promise<IngredientDetection> {
  const response = await fetch(apiUrl("/api/v1/ingredients/detect"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image_url: imageUrl, hint }),
  });
  if (!response.ok) {
    throw new Error(await errorMessage(response, "图片食材识别失败"));
  }
  return response.json();
}


export async function streamChat(
  request: StreamChatRequest,
  onEvent: (event: StreamEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const response = await fetch(apiUrl("/api/v1/chat/stream"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: request.message,
      image_url: request.imageUrl,
      thread_id: request.threadId,
      confirmed_ingredients: request.confirmedIngredients || [],
    }),
    signal,
  });

  if (!response.ok) {
    throw new Error(await errorMessage(response, "菜谱请求失败"));
  }
  if (!response.body) {
    throw new Error("浏览器无法读取流式响应");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const consumeLine = (line: string) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    try {
      onEvent(JSON.parse(trimmed) as StreamEvent);
    } catch {
      throw new Error("服务器返回了无法解析的事件");
    }
  };

  while (true) {
    const { done, value } = await reader.read();
    buffer += decoder.decode(value || new Uint8Array(), { stream: !done });

    let newlineIndex = buffer.indexOf("\n");
    while (newlineIndex >= 0) {
      consumeLine(buffer.slice(0, newlineIndex));
      buffer = buffer.slice(newlineIndex + 1);
      newlineIndex = buffer.indexOf("\n");
    }

    if (done) {
      consumeLine(buffer);
      break;
    }
  }
}


interface ApiMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  image_url?: string | null;
  result?: Message["result"] | null;
  created_at?: string;
}


export async function getChatHistory(threadId: string): Promise<Message[]> {
  const query = new URLSearchParams({ thread_id: threadId });
  const response = await fetch(apiUrl("/api/v1/chat/messages?" + query));
  if (!response.ok) {
    throw new Error(await errorMessage(response, "获取聊天记录失败"));
  }
  const data = (await response.json()) as { messages: ApiMessage[] };
  return data.messages.map((message, index) => ({
    id: "server-" + message.id + "-" + index,
    role: message.role,
    content: message.content,
    imageUrl: message.image_url || undefined,
    result: message.result || undefined,
    timestamp: message.created_at
      ? Date.parse(message.created_at)
      : Date.now() + index,
  }));
}


export async function getConversationThreads(): Promise<ConversationThread[]> {
  const response = await fetch(apiUrl("/api/v1/chat/threads"));
  if (!response.ok) {
    throw new Error(await errorMessage(response, "获取会话列表失败"));
  }
  const data = (await response.json()) as { threads: ConversationThread[] };
  return data.threads;
}


export async function deleteConversationThread(threadId: string): Promise<void> {
  const response = await fetch(
    apiUrl("/api/v1/chat/threads/" + encodeURIComponent(threadId)),
    { method: "DELETE" },
  );
  if (!response.ok) {
    throw new Error(await errorMessage(response, "删除会话失败"));
  }
}


export async function getSystemStatus(): Promise<{
  status: "ok" | "degraded";
  rag_ready: boolean;
  recipe_chunks: number;
}> {
  const response = await fetch(apiUrl("/api/v1/system/status"));
  if (!response.ok) {
    throw new Error(await errorMessage(response, "获取系统状态失败"));
  }
  return response.json();
}
