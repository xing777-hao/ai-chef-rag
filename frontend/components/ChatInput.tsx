"use client";

import {
  ChangeEvent,
  KeyboardEvent,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  ImagePlus,
  Send,
  SlidersHorizontal,
  Square,
  X,
} from "lucide-react";

import { CookingPreferences } from "@/types/chat";


interface ChatInputProps {
  onSend: (
    text: string,
    file: File | undefined,
    preferences: CookingPreferences,
  ) => void;
  disabled?: boolean;
  onStop?: () => void;
}


const preferenceTags = ["少油", "低盐", "不辣", "素食"];


export function ChatInput({ onSend, disabled = false, onStop }: ChatInputProps) {
  const [text, setText] = useState("");
  const [file, setFile] = useState<File>();
  const [fileError, setFileError] = useState("");
  const [showPreferences, setShowPreferences] = useState(false);
  const [preferences, setPreferences] = useState<CookingPreferences>({
    maxMinutes: null,
    servings: 2,
    tags: [],
  });
  const fileInputRef = useRef<HTMLInputElement>(null);
  const textAreaRef = useRef<HTMLTextAreaElement>(null);
  const previewUrl = useMemo(
    () => (file ? URL.createObjectURL(file) : ""),
    [file],
  );

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  useEffect(() => {
    const textArea = textAreaRef.current;
    if (!textArea) return;
    textArea.style.height = "auto";
    textArea.style.height = Math.min(textArea.scrollHeight, 144) + "px";
  }, [text]);

  const selectFile = (selectedFile?: File) => {
    setFileError("");
    if (!selectedFile) return;
    if (!selectedFile.type.startsWith("image/")) {
      setFileError("请选择图片文件");
      return;
    }
    if (selectedFile.size > 10 * 1024 * 1024) {
      setFileError("图片不能超过 10MB");
      return;
    }
    setFile(selectedFile);
  };

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    selectFile(event.target.files?.[0]);
  };

  const handleSend = () => {
    const cleanText = text.trim();
    if (disabled || (!cleanText && !file)) return;
    const selectedFile = file;
    setText("");
    setFile(undefined);
    if (fileInputRef.current) fileInputRef.current.value = "";
    onSend(cleanText, selectedFile, preferences);
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  const toggleTag = (tag: string) => {
    setPreferences((current) => ({
      ...current,
      tags: current.tags.includes(tag)
        ? current.tags.filter((item) => item !== tag)
        : [...current.tags, tag],
    }));
  };

  return (
    <div className="bg-white">
      {showPreferences && (
        <div className="border-b border-zinc-200 px-3 py-3 sm:px-5">
          <div className="mx-auto grid max-w-4xl gap-3 sm:grid-cols-[1fr_auto_auto] sm:items-end">
            <fieldset>
              <legend className="mb-2 text-xs font-medium text-zinc-600">
                饮食偏好
              </legend>
              <div className="flex flex-wrap gap-x-4 gap-y-2">
                {preferenceTags.map((tag) => (
                  <label key={tag} className="flex items-center gap-2 text-sm text-zinc-700">
                    <input
                      type="checkbox"
                      checked={preferences.tags.includes(tag)}
                      onChange={() => toggleTag(tag)}
                      className="h-4 w-4 accent-orange-600"
                    />
                    {tag}
                  </label>
                ))}
              </div>
            </fieldset>

            <label className="text-xs font-medium text-zinc-600">
              最长时间
              <select
                value={preferences.maxMinutes || ""}
                onChange={(event: ChangeEvent<HTMLSelectElement>) =>
                  setPreferences((current) => ({
                    ...current,
                    maxMinutes: event.target.value
                      ? Number(event.target.value)
                      : null,
                  }))
                }
                className="control-input mt-1 block h-9 min-w-28 text-sm"
              >
                <option value="">不限</option>
                <option value="15">15 分钟</option>
                <option value="30">30 分钟</option>
                <option value="60">60 分钟</option>
              </select>
            </label>

            <label className="text-xs font-medium text-zinc-600">
              人数
              <input
                type="number"
                min={1}
                max={20}
                value={preferences.servings}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  setPreferences((current) => ({
                    ...current,
                    servings: Math.max(1, Math.min(20, Number(event.target.value) || 1)),
                  }))
                }
                className="control-input mt-1 block h-9 w-20 text-sm"
              />
            </label>
          </div>
        </div>
      )}

      <div className="mx-auto max-w-4xl px-3 py-3 sm:px-5">
        {previewUrl && (
          <div className="mb-3 flex items-start gap-3">
            <div className="relative">
              <img
                src={previewUrl}
                alt="待上传图片"
                className="h-20 w-24 rounded-md border border-zinc-200 object-cover"
              />
              <button
                type="button"
                onClick={() => setFile(undefined)}
                className="absolute -right-2 -top-2 flex h-6 w-6 items-center justify-center rounded-full bg-zinc-900 text-white"
                title="移除图片"
                aria-label="移除图片"
              >
                <X size={13} />
              </button>
            </div>
            <div className="min-w-0 text-xs text-zinc-500">
              <p className="truncate font-medium text-zinc-700">{file?.name}</p>
              <p className="mt-1">等待食材识别</p>
            </div>
          </div>
        )}

        {fileError && (
          <p className="mb-2 text-xs text-red-600" role="alert">
            {fileError}
          </p>
        )}

        <div className="flex items-end gap-2">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={disabled}
            className="icon-button h-10 w-10"
            title="上传食材图片"
            aria-label="上传食材图片"
          >
            <ImagePlus size={19} />
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp,image/gif"
            onChange={handleFileChange}
            disabled={disabled}
            className="hidden"
          />

          <button
            type="button"
            onClick={() => setShowPreferences((current) => !current)}
            disabled={disabled}
            className="icon-button h-10 w-10"
            title="烹饪偏好"
            aria-label="烹饪偏好"
            aria-pressed={showPreferences}
          >
            <SlidersHorizontal size={18} />
          </button>

          <textarea
            ref={textAreaRef}
            value={text}
            onChange={(event: ChangeEvent<HTMLTextAreaElement>) =>
              setText(event.target.value)
            }
            onKeyDown={handleKeyDown}
            placeholder="输入现有食材或想吃的菜…"
            rows={1}
            disabled={disabled}
            className="min-h-10 max-h-36 flex-1 resize-none rounded-lg border border-zinc-300 bg-zinc-50 px-3 py-2 text-sm leading-6 text-zinc-900 outline-none transition-colors placeholder:text-zinc-400 focus:border-orange-500 focus:bg-white focus:ring-2 focus:ring-orange-100 disabled:cursor-not-allowed disabled:bg-zinc-100"
          />

          {disabled && onStop ? (
            <button
              type="button"
              onClick={onStop}
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-zinc-900 text-white hover:bg-zinc-700"
              title="停止生成"
              aria-label="停止生成"
            >
              <Square size={15} fill="currentColor" />
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSend}
              disabled={disabled || (!text.trim() && !file)}
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-md bg-orange-600 text-white transition-colors hover:bg-orange-700 disabled:cursor-not-allowed disabled:bg-zinc-300"
              title="发送"
              aria-label="发送"
            >
              <Send size={18} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
