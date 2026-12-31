"use client";

import React, { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

interface AuthConfigResponse {
  google_oauth_enabled: boolean;
  google_setup_doc: string;
}

export function GoogleAuthButton({
  label = "Continue with Google",
}: {
  label?: string;
}) {
  const [enabled, setEnabled] = useState<boolean | null>(null);

  useEffect(() => {
    apiRequest<AuthConfigResponse>("/auth/config", { auth: false })
      .then((res) => setEnabled(res.google_oauth_enabled))
      .catch(() => setEnabled(false));
  }, []);

  const handleClick = () => {
    window.location.href = `${API_BASE}/auth/google/start`;
  };

  return (
    <div className="space-y-2">
      <button
        type="button"
        onClick={handleClick}
        className="nm-raised-sm nm-pressed flex h-11 w-full items-center justify-center gap-2.5 rounded-btn px-4 text-sm font-semibold text-ink-900 transition-all duration-150 hover:bg-hover-surface focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">
          <path
            fill="#4285F4"
            d="M23.49 12.27c0-.79-.07-1.54-.19-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58v3h3.86c2.26-2.09 3.56-5.17 3.56-8.82z"
          />
          <path
            fill="#34A853"
            d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.86-3c-1.08.72-2.45 1.16-4.07 1.16-3.13 0-5.78-2.11-6.73-4.96H1.29v3.09C3.26 21.3 7.31 24 12 24z"
          />
          <path
            fill="#FBBC05"
            d="M5.27 14.29c-.25-.72-.38-1.49-.38-2.29s.14-1.57.38-2.29V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.98-3.09z"
          />
          <path
            fill="#EA4335"
            d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.98 3.09c.95-2.85 3.6-4.96 6.73-4.96z"
          />
        </svg>
        <span>{label}</span>
      </button>
      {enabled === false && (
        <p className="text-center text-[11px] text-ink-500">
          Google OAuth needs <code className="font-mono">GOOGLE_CLIENT_ID</code>{" "}
          &amp; <code className="font-mono">GOOGLE_CLIENT_SECRET</code> in
          backend <code className="font-mono">.env</code> (see{" "}
          <span className="font-semibold text-ink-700">
            docs/GOOGLE_OAUTH_SETUP.md
          </span>
          ).
        </p>
      )}
    </div>
  );
}
