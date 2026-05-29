"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import { LogIn } from "lucide-react";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/lib/store/auth-store";
import { getErrorMessage } from "@/lib/format";

export default function LoginPage() {
  const router = useRouter();
  const login = useAuthStore((state) => state.login);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setIsSubmitting(true);
    try {
      const token = await authApi.login({ email, password });
      await login(token.access_token, token.refresh_token);
      toast.success("Logged in");
      router.push("/");
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="app-page">
      <form className="app-form" onSubmit={submit}>
        <div className="app-heading">
          <div>
            <h1>Log in</h1>
            <p>Use your marketplace account.</p>
          </div>
        </div>
        <label>
          Email
          <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
        </label>
        <label>
          Password
          <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" required />
        </label>
        <button className="app-button" disabled={isSubmitting} type="submit">
          <LogIn size={18} />
          Log in
        </button>
        <p className="app-muted">
          No account? <Link href="/signup">Sign up</Link>
        </p>
      </form>
    </div>
  );
}
