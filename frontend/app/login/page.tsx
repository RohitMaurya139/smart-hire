"use client";

import React, { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

import { GoogleAuthButton } from "@/components/auth/google-auth-button";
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
      ? OAUTH_ERROR_MESSAGES[oauthErrorKey] ?? "Authentication failed. Please try again."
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
    <div className="flex min-h-screen items-center justify-center bg-[#F5F1E8] px-4 py-12">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center">
          <Link href="/" className="inline-flex">
            <BrandLogo variant="lockup" size="lg" />
          </Link>
          <h1 className="mt-5 text-2xl font-semibold tracking-tight text-ink-900">
            Sign in to SmartHire
          </h1>
          <p className="mt-1 text-sm text-ink-500">
            Access your recruitment workspace and hiring pipeline.
          </p>
        </div>

        <Card className="space-y-5 p-6">
          {error && <Alert tone="error" message={error} />}

          <GoogleAuthButton label="Continue with Google" />

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-ink-200" />
            </div>
            <div className="relative flex justify-center text-[11px] uppercase tracking-wider">
              <span className="bg-white px-2.5 text-ink-400">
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
            className="font-medium text-brand-600 hover:text-brand-700"
          >
            Create a workspace
          </Link>
        </p>
      </div>
    </div>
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
