import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "School Textbook Material",
  description: "School English textbooks and worksheets",
  icons: {
    icon: "/favicon.svg",
    shortcut: "/favicon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head><script type="module" src="/materials/native-print.mjs" /><script src="/materials/true-false/resume-view.js?v=2" defer /></head>
      <body className="antialiased">{children}</body>
    </html>
  );
}
