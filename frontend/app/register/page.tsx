"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { GoogleAuthButton } from "@/components/auth/google-auth-button";
import { SoftForestBackground } from "@/components/background/soft-forest-background";
import { ThemeToggle } from "@/components/theme/theme-provider";
import { BrandLogo } from "@/components/ui/brand-logo";
import { Alert, Button, Card, Field, Input } from "@/components/ui/primitives";
import { AuthProvider, useAuth } from "@/features/auth/auth-context";
import { ApiError } from "@/lib/api";

function RegisterForm() {
  const { context, loading, register } = useAuth();
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [organizationName, setOrganizationName] = useState("");
  const [industry, setIndustry] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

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
      await register({
        full_name: fullName,
        organization_name: organizationName,
        industry: industry || undefined,
        email,
        password,
      });
      router.replace("/dashboard");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Unable to create workspace right now."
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
            Create your workspace
          </h1>
          <p className="mt-1.5 text-sm text-ink-600">
            First-time Google users complete workspace setup right after sign-in.
          </p>
        </div>

        <Card variant="elevated" className="space-y-5 p-7">
          {error && <Alert tone="error" message={error} />}

          <GoogleAuthButton label="Sign up with Google" />

          <div className="relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-border" />
            </div>
            <div className="relative flex justify-center text-[11px] font-semibold uppercase tracking-wider">
              <span className="bg-soft-card px-3 text-ink-500">
                Or register with work email
              </span>
            </div>
          </div>

          <form onSubmit={(e) => void handleSubmit(e)} className="space-y-4">
            <Field label="Your full name" required>
              <Input
                required
                placeholder="Ananya Sharma"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
            </Field>
            <Field label="Organization / agency name" required>
              <Input
                required
                placeholder="Kaveri Tech Solutions"
                value={organizationName}
                onChange={(e) => setOrganizationName(e.target.value)}
              />
            </Field>
            <Field label="Industry (optional)">
              <Input
                placeholder="Software Services, Staffing, Fintech..."
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
              />
            </Field>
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
            <Field
              label="Password"
              required
              hint="Minimum 8 characters with at least one letter and one number."
            >
              <Input
                type="password"
                required
                minLength={8}
                autoComplete="new-password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </Field>
            <Button type="submit" className="w-full" loading={submitting}>
              Create workspace
            </Button>
          </form>
        </Card>

        <p className="text-center text-sm text-ink-600">
          Already have an account?{" "}
          <Link
            href="/login"
            className="font-semibold text-forest underline decoration-brass underline-offset-4 hover:text-evergreen dark:text-sage dark:hover:text-ivory"
          >
            Sign in
          </Link>
        </p>
      </div>
      </div>
    </SoftForestBackground>
  );
}

export default function RegisterPage() {
  return (
    <AuthProvider>
      <RegisterForm />
    </AuthProvider>
  );
}
