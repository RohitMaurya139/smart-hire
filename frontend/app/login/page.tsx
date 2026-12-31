"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

import { GoogleAuthButton } from "@/components/auth/google-auth-button";
import { SoftForestBackground } from "@/components/background/soft-forest-background";
import { ThemeToggle } from "@/components/theme/theme-provider";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Alert, Button, Card, Field, Input } from "@/components/ui/primitives";
import { AuthProvider, useAuth } from "@/features/auth/auth-context";
import { ApiError } from "@/lib/api";

const OAUTH_ERROR_MESSAGES: Record<string, string> = {
  google_not_configured:
    "Google OAuth is not configured on this server yet. Add GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET to backend .env (see docs/GOOGLE_OAUTH_SETUP.md).",
  google_auth_failed:
    "Google sign-in could not be verified. Please try again.",
  oauth_cancelled: "Google sign-in was cancelled.",
};

function LoginForm() {
  const { context, loading, login } = useAuth();
  const router = useRouter();
  const searchParams = useSearchParams();
  const oauthErrorKey = searchParams.get("error");

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(
    oauthErrorKey
      ? OAUTH_ERROR_MESSAGES[oauthErrorKey] ??
          "Authentication failed. Please try again."
      : null
  );
  const [submitting, setSubmitting] = useState(false);

  // Returning authenticated users go straight to their dashboard
  useEffect(() => {
    if (!loading && context) {
      router.replace("/dashboard");
    }
  }, [loading, context, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      router.replace("/dashboard");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to sign in right now."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <SoftForestBackground variant="auth">
      <div className="relative flex min-h-screen items-center justify-center px-4 py-12">
      <div className="absolute right-5 top-5">
        <ThemeToggle />
      </div>

      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <Link
            href="/"
            className="logo-plate inline-flex rounded-input px-3.5 py-2 shadow-soft"
          >
            <BrandLogo variant="lockup" size="md" />
          </Link>
          <h1 className="mt-6 text-2xl font-bold tracking-tight text-ink-900">
            Sign in to SmartHire
          </h1>
          <p className="mt-1.5 text-sm text-ink-600">
            Access your recruitment workspace and hiring pipeline.
          </p>
        </div>

        <Card variant="elevated" className="space-y-5 p-7">
          {error && <Alert tone="error" message={error} />}

          <GoogleAuthButton label="Continue with Google" />

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-border" />
            </div>
            <div className="relative flex justify-center text-[11px] font-semibold uppercase tracking-wider">
              <span className="bg-soft-card px-3 text-ink-500">
                Or continue with email
              </span>
            </div>
          </div>

          <form onSubmit={(e) => void handleSubmit(e)} className="space-y-4">
            <Field label="Work email" required>
              <Input
                type="email"
                required
                autoComplete="email"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </Field>
            <Field label="Password" required>
              <Input
                type="password"
                required
                autoComplete="current-password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </Field>
            <Button type="submit" className="w-full" loading={submitting}>
              Sign in
            </Button>
          </form>
        </Card>

        <p className="text-center text-sm text-ink-600">
          New to SmartHire?{" "}
          <Link
            href="/register"
            className="font-semibold text-forest underline decoration-brass underline-offset-4 hover:text-evergreen dark:text-sage dark:hover:text-ivory"
          >
            Create a workspace
          </Link>
        </p>
      </div>
      </div>
    </SoftForestBackground>
  );
}

export default function LoginPage() {
  return (
    <AuthProvider>
      <Suspense fallback={null}>
        <LoginForm />
      </Suspense>
    </AuthProvider>
  );
}
