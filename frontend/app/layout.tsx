import type { Metadata } from "next";

import { MotionRoot } from "@/components/motion/motion-primitives";
import "./globals.css";

export const metadata: Metadata = {
  title: "SmartHire — Hire Smarter. Grow Faster.",
  description:
    "Intelligent recruitment workspace for SMBs, HR teams, and recruitment agencies. Manage jobs, structured resumes, explainable matching, interviews, and hiring pipelines in one place.",
  icons: {
    icon: "/brand/smarthire-favicon.svg",
    shortcut: "/brand/smarthire-favicon.svg",
    apple: "/brand/smarthire-icon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-ivory font-sans text-ink-900">
        <MotionRoot>{children}</MotionRoot>
      </body>
    </html>
  );
}
