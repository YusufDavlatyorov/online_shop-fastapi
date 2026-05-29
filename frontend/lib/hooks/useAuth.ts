"use client";

import { useAuthStore } from "../store/auth-store";
import { UserRole } from "../types";

export function useAuth() {
  const { user, token, isLoading, logout, setUser } = useAuthStore();

  const isAuthenticated = !!user && !!token;
  const isSeller = user?.role === UserRole.seller || user?.role === UserRole.admin;
  const isAdmin = user?.role === UserRole.admin;
  const isBuyer = user?.role === UserRole.buyer;

  return {
    user,
    token,
    isLoading,
    isAuthenticated,
    isSeller,
    isAdmin,
    isBuyer,
    logout,
    setUser,
  };
}
