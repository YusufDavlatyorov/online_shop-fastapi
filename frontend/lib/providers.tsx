"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "react-hot-toast";
import { useEffect, useState } from "react";
import { useAuthStore } from "./store/auth-store";

function AuthHydrator({ children }: { children: React.ReactNode }) {
  const restoreSession = useAuthStore((s) => s.restoreSession);
  const isHydrated = useAuthStore((s) => s.isHydrated);

  useEffect(() => {
    restoreSession();
  }, [restoreSession]);

  if (!isHydrated) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner" />
      </div>
    );
  }

  return <>{children}</>;
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: { staleTime: 30_000, retry: 1, refetchOnWindowFocus: false },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>
      <AuthHydrator>{children}</AuthHydrator>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: "#1E293B",
            color: "#F1F5F9",
            borderRadius: "12px",
            border: "1px solid rgba(99,102,241,0.3)",
          },
          success: { iconTheme: { primary: "#22C55E", secondary: "#F1F5F9" } },
          error: { iconTheme: { primary: "#EF4444", secondary: "#F1F5F9" } },
        }}
      />
    </QueryClientProvider>
  );
}
