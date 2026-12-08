'use client';

import { ReactNode } from 'react';

interface AuthLayoutProps {
  children: ReactNode;
  title: string;
  subtitle?: string;
}

export function AuthLayout({ children, title, subtitle }: AuthLayoutProps) {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-50 dark:bg-gray-900 px-4 py-12 sm:px-6 lg:px-8">
      <div className="w-full max-w-[400px]">
        {/* Logo/Brand - centered logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-12 h-12 mb-6">
            <img src="/icon.svg" alt="MediAgent Logo" className="w-12 h-12 rounded-xl shadow-md shadow-blue-500/20" />
          </div>

          {/* Title */}
          <h1 className="text-[32px] font-semibold text-gray-900 dark:text-white mb-3 tracking-tight leading-tight">
            {title}
          </h1>

          {subtitle && (
            <p className="text-base text-gray-600 dark:text-gray-400">
              {subtitle}
            </p>
          )}
        </div>

        {/* Form Content - no card wrapper, just the form */}
        <div className="w-full">
          {children}
        </div>

        {/* Footer */}
        <div className="mt-8 text-center">
          <p className="text-xs text-gray-500 dark:text-gray-400">
            By continuing, you agree to MediAgent's Terms of Service and Privacy Policy.
          </p>
        </div>
      </div>
    </div>
  );
}
