import { create } from "zustand";
import type { User } from "../types";
import { authApi } from "../api";

interface AuthState {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isHydrated: boolean;

  login: (access_token: string, refresh_token: string) => Promise<void>;
  logout: () => void;
  setUser: (user: User) => void;
  restoreSession: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  isLoading: true,
  isHydrated: false,

  login: async (access_token: string, refresh_token: string) => {
    localStorage.setItem("access_token", access_token);
    localStorage.setItem("refresh_token", refresh_token);
    set({ token: access_token, isLoading: true });
    try {
      const user = await authApi.me();
      set({ user, isLoading: false });
    } catch {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      set({ user: null, token: null, isLoading: false });
    }
  },

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    set({ user: null, token: null });
  },

  setUser: (user: User) => set({ user }),

  restoreSession: async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      set({ isLoading: false, isHydrated: true });
      return;
    }
    set({ token, isLoading: true });
    try {
      const user = await authApi.me();
      set({ user, isLoading: false, isHydrated: true });
    } catch {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      set({ user: null, token: null, isLoading: false, isHydrated: true });
    }
  },
}));
