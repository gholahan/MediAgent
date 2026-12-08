'use client';

import { useRouter, usePathname } from 'next/navigation';
import { useEffect } from 'react';
import { useUserStore } from './user.store';
import { useLogin, useSignup, useLogout, useMe } from './api/auth.queries';

export function useAuth() {
  const user = useUserStore((state) => state.user);
  const pathname = usePathname();

  const isAuthPage = pathname?.startsWith('/login') || pathname?.startsWith('/signup');

  const loginMutation = useLogin();
  const signupMutation = useSignup();
  const logoutMutation = useLogout();

  // Disable useMe during active login/signup mutations to prevent race condition
  // Also disable on auth pages (login/signup) to avoid disruption
  const isMutating = loginMutation.isPending || signupMutation.isPending;
  const { data: fetchedUser, isLoading } = useMe(!isAuthPage && !isMutating && pathname !== null);

  const effectiveUser = user || fetchedUser || null;

  return {
    user: effectiveUser,
    isLoading,
    isAuthenticated: !!effectiveUser,

    login: loginMutation.mutate,
    signup: signupMutation.mutate,
    logout: logoutMutation.mutate,

    isLoggingIn: loginMutation.isPending,
    isSigningUp: signupMutation.isPending,
    isLoggingOut: logoutMutation.isPending,

    loginError: loginMutation.error,
    signupError: signupMutation.error,
    logoutError: logoutMutation.error,
  };
}

export function useRequireAuth() {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  return { isLoading, isAuthenticated };
}

export function useRedirectIfAuthenticated() {
  const router = useRouter();
  const user = useUserStore((state) => state.user);
  const isAuthenticated = !!user;

  useEffect(() => {
    if (isAuthenticated) {
      router.push('/');
    }
  }, [isAuthenticated, router]);

  return { isLoading: false };
}
