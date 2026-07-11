import type { Metadata } from "next";

import "./globals.css";


export const metadata: Metadata = {
  title: "AI 私人厨师",
  description: "基于图片识别、本地 RAG 与联网检索的菜谱助手",
};


export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
