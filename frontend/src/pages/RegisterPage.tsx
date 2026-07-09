import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api, setToken } from "../services/api";
import { AuthShell } from "./LoginPage";

export function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", password: "", confirmation: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (form.password !== form.confirmation) {
      setError("Passwords do not match.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const result = await api<{ access_token: string }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          email: form.email,
          password: form.password,
          password_confirmation: form.confirmation,
        }),
      });
      setToken(result.access_token);
      navigate("/");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Registration failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthShell title="Create account" subtitle="Use an account to keep imported data isolated.">
      <form className="space-y-4" onSubmit={submit}>
        {[
          ["Email", "email", "email", "email"],
          ["Password", "password", "password", "new-password"],
          ["Confirm password", "confirmation", "password", "new-password"],
        ].map(([label, key, type, autoComplete]) => (
          <label className="block" key={key}>
            <span className="label">{label}</span>
            <input
              className="field"
              type={type}
              autoComplete={autoComplete}
              minLength={type === "password" ? 8 : undefined}
              required
              value={form[key as keyof typeof form]}
              onChange={(event) => setForm({ ...form, [key]: event.target.value })}
            />
          </label>
        ))}
        {error && <p className="text-sm text-red-700">{error}</p>}
        <button className="btn-primary w-full" disabled={loading}>
          {loading ? "Creating account…" : "Create account"}
        </button>
        <p className="text-center text-sm text-slate-600">
          Already registered?{" "}
          <Link className="font-semibold text-brand-700 hover:underline" to="/login">
            Sign in
          </Link>
        </p>
      </form>
    </AuthShell>
  );
}
