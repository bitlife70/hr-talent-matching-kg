import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'GraphTalk - HR 지식그래프 탐색기',
  description: '한국어 자연어로 HR 온톨로지 그래프를 탐색합니다',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      <body className="min-h-screen bg-gray-50">
        {children}
      </body>
    </html>
  );
}
