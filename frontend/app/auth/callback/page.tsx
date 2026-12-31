"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { Alert, PageLoader } from "@/components/ui/primitives";
import { setStoredToken } from "@/lib/api";

export default function AuthCallbackPage() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const rawHash = window.location.hash.startsWith("#")
      ? window.location.hash.slice(1)
      : window.location.hash;
    const params = new URLSearchParams(rawHash);
    const token = params.get("token");
    const nextPath =
      params.get("next") === "/onboarding" ? "/onboarding" : "/dashboard";

    // Scrub token from browser address bar immediately
    window.history.replaceState(null, "", window.location.pathname);

    if (!token) {
      setError("Missing authentication token from OAuth callback.");
      const timer = window.setTimeout(
        () => router.replace("/login?error=google_auth_failed"),
        1500
      );
      return () => window.clearTimeout(timer);
    }

    setStoredToken(token);
    router.replace(nextPath);
  }, [router]);

  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-soft-forest p-4">
        <div className="max-w-md">
          <Alert tone="error" message={error} />
        </div>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-soft-forest">
      <PageLoader label="Verifying your session..." />
    </div>
  );
}
