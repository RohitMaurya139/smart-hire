"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Menu, X } from "lucide-react";

import { ThemeToggle } from "@/components/theme/theme-provider";
import { BrandLogo } from "@/components/ui/brand-logo";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/#product", label: "Product" },
  { href: "/#features", label: "Features" },
  { href: "/#how-it-works", label: "How It Works" },
  { href: "/#security", label: "About" },
  { href: "/#faq", label: "FAQ" },
];

export function MarketingNavbar() {
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={cn(
        "sticky top-0 z-40 transition-all duration-300",
        scrolled
          ? "border-b border-border/90 bg-soft-forest/95 shadow-soft backdrop-blur-md"
          : "border-b border-transparent bg-soft-forest/80 backdrop-blur-sm"
      )}
    >
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
        <Link
          href="/"
          className="logo-plate inline-flex shrink-0 items-center rounded-btn px-2 py-1 focus:outline-none dark:shadow-sm"
        >
          <BrandLogo variant="lockup" size="sm" />
        </Link>

        <nav
          aria-label="Primary navigation"
          className="hidden items-center gap-1 md:flex"
        >
          {LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="rounded-btn px-3 py-1.5 text-sm font-medium text-ink-600 transition-colors duration-150 hover:bg-hover-surface hover:text-ink-900"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden items-center gap-2.5 md:flex">
          <ThemeToggle />
          <Link
            href="/login"
            className="nm-raised-sm nm-pressed rounded-btn px-3.5 py-2 text-sm font-semibold text-ink-900 transition-all hover:bg-hover-surface"
          >
            Login
          </Link>
          <Link
            href="/register"
            className="nm-brand-btn rounded-btn px-4 py-2 text-sm font-semibold transition-all"
          >
            Get Started
          </Link>
        </div>

        <div className="flex items-center gap-2 md:hidden">
          <ThemeToggle />
          <button
            type="button"
            aria-label={open ? "Close menu" : "Open menu"}
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
            className="nm-raised-sm nm-pressed flex h-9 w-9 items-center justify-center rounded-btn text-ink-900"
          >
            {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {open && (
        <div className="border-t border-border bg-soft-forest px-4 pb-5 pt-3 shadow-popover md:hidden">
          <nav className="flex flex-col space-y-1 text-sm font-medium text-ink-800">
            {LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className="rounded-btn px-3 py-2.5 hover:bg-hover-surface"
              >
                {link.label}
              </Link>
            ))}
          </nav>
          <div className="mt-4 flex flex-col gap-2.5 border-t border-border pt-4">
            <Link
              href="/login"
              onClick={() => setOpen(false)}
              className="nm-raised-sm rounded-btn px-4 py-2.5 text-center text-sm font-semibold text-ink-900"
            >
              Login
            </Link>
            <Link
              href="/register"
              onClick={() => setOpen(false)}
              className="nm-brand-btn rounded-btn px-4 py-2.5 text-center text-sm font-semibold"
            >
              Get Started
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
