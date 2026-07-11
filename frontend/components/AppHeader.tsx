import { Database, Menu, Plus } from "lucide-react";


interface AppHeaderProps {
  title: string;
  ragReady: boolean | null;
  onOpenSidebar: () => void;
  onNew: () => void;
}


export function AppHeader({
  title,
  ragReady,
  onOpenSidebar,
  onNew,
}: AppHeaderProps) {
  return (
    <header className="flex h-16 items-center border-b border-zinc-200 bg-white px-3 sm:px-5">
      <button
        type="button"
        onClick={onOpenSidebar}
        className="icon-button mr-2 lg:hidden"
        title="打开会话栏"
        aria-label="打开会话栏"
      >
        <Menu size={19} />
      </button>

      <div className="min-w-0 flex-1">
        <h1 className="truncate text-sm font-semibold text-zinc-950">{title}</h1>
        <div className="mt-0.5 flex items-center gap-1.5 text-xs text-zinc-500">
          <Database
            size={12}
            className={ragReady ? "text-emerald-600" : "text-amber-600"}
          />
          {ragReady === null
            ? "正在检查本地菜谱库"
            : ragReady
              ? "本地菜谱库已就绪"
              : "本地菜谱库未就绪"}
        </div>
      </div>

      <button
        type="button"
        onClick={onNew}
        className="icon-button lg:hidden"
        title="新建会话"
        aria-label="新建会话"
      >
        <Plus size={19} />
      </button>
    </header>
  );
}
