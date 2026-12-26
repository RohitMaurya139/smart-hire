"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Menu, X } from "lucide-react";

import { BrandLogo } from "@/components/ui/brand-logo";

const LINKS = [
  { href: "/#product", label: "Product" },
  { href: "/#features", label: "Features" },
  { href: "/#how-it-works", label: "How It Works" },
  { href: "/#security", label: "About" },
  { href: "/#faq", label: "FAQ" },
];

export function MarketingNavbar() {
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-[#E1E6DF]/90 bg-[#F5F1E8]/92 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
        <Link href="/" className="shrink-0 focus:outline-none">
          <BrandLogo variant="lockup" size="sm" />
        </Link>

        <nav
          aria-label="Primary navigation"
          className="hidden items-center gap-7 text-sm font-medium text-[#63716A] md:flex"
        >
          {LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="transition-colors hover:text-[#102B25]"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          <Link
            href="/login"
            className="rounded-lg px-3 py-2 text-sm font-medium text-[#172923] transition-colors hover:bg-[#EDF2EC]"
          >
            Sign In
          </Link>
          <Link
            href="/register"
            className="rounded-lg bg-[#173B32] px-4 py-2 text-sm font-medium text-[#F5F1E8] shadow-sm transition-colors hover:bg-[#102B25]"
          >
            Get Started
          </Link>
        </div>

        <button
          type="button"
          aria-label={open ? "Close menu" : "Open menu"}
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          className="rounded-lg p-2 text-[#172923] hover:bg-[#EDF2EC] md:hidden"
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-[#E1E6DF] bg-[#F5F1E8] px-4 pb-5 pt-3 md:hidden">
          <nav className="flex flex-col space-y-1 text-sm font-medium text-[#172923]">
            {LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className="rounded-lg px-3 py-2 hover:bg-[#EDF2EC]"
              >
                {link.label}
              </Link>
            ))}
          </nav>
          <div className="mt-4 flex flex-col gap-2 border-t border-[#E1E6DF] pt-4">
            <Link
              href="/login"
              onClick={() => setOpen(false)}
              className="rounded-lg border border-[#E1E6DF] bg-white px-4 py-2 text-center text-sm font-medium text-[#172923]"
            >
              Sign In
            </Link>
            <Link
              href="/register"
              onClick={() => setOpen(false)}
              className="rounded-lg bg-[#173B32] px-4 py-2 text-center text-sm font-medium text-[#F5F1E8]"
            >
              Get Started
            </Link>
          </div>
        </div>
      )}
    </header>
  );
}
