"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import { UserPlus } from "lucide-react";
import { authApi } from "@/lib/api";
import { UserRole } from "@/lib/types";
import { getErrorMessage } from "@/lib/format";

export default function SignupPage() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>(UserRole.buyer);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setIsSubmitting(true);
    try {
      await authApi.signup({ full_name: fullName, email, password, role });
      toast.success("Account created");
      router.push("/login");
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
            <h1>Sign up</h1>
            <p>Create a buyer or seller account.</p>
          </div>
        </div>
        <label>
          Full name
          <input value={fullName} onChange={(event) => setFullName(event.target.value)} required minLength={2} />
        </label>
        <label>
          Email
          <input value={email} onChange={(event) => setEmail(event.target.value)} type="email" required />
        </label>
        <label>
          Password
          <input
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            type="password"
            required
            minLength={8}
          />
        </label>
        <label>
          Role
          <select value={role} onChange={(event) => setRole(event.target.value as UserRole)}>
            <option value={UserRole.buyer}>Buyer</option>
            <option value={UserRole.seller}>Seller</option>
          </select>
        </label>
        <button className="app-button" disabled={isSubmitting} type="submit">
          <UserPlus size={18} />
          Create account
        </button>
        <p className="app-muted">
          Already registered? <Link href="/login">Log in</Link>
        </p>
      </form>
    </div>
  );
}
