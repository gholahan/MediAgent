'use client';

import { useRedirectIfAuthenticated } from '@/features/auth/use-auth.hook';
import { AuthLayout } from '@/features/auth/components/auth-layout';
import { SignupForm } from '@/features/auth/components/signup-form';

export default function SignupPage() {
  const { isLoading } = useRedirectIfAuthenticated();

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gray-50 dark:bg-gray-900">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
      </div>
    );
  }

  return (
    <AuthLayout
      title="Create your account"
      subtitle="Get started with MediAgent today"
    >
      <SignupForm />
    </AuthLayout>
  );
}
