import type { Metadata } from "next";

import { MotionRoot } from "@/components/motion/motion-primitives";
import { ThemeProvider } from "@/components/theme/theme-provider";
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

const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem('smarthire_theme');if(t==='dark'){document.documentElement.classList.add('dark');}}catch(e){}})();`;

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="min-h-screen bg-soft-forest font-sans text-ink-900 transition-colors duration-200">
        <ThemeProvider>
          <MotionRoot>{children}</MotionRoot>
        </ThemeProvider>
      </body>
    </html>
  );
}
