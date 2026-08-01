import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Terminal } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err: any) {
      setError(
        err.response?.data?.detail ?? "Couldn't sign you in. Check your details and try again."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="relative flex h-screen items-center justify-center overflow-hidden bg-ink-950">
      <div className="scanline" />

      <div className="relative w-full max-w-sm rounded-lg border border-ink-700 bg-ink-900 p-8">
        <div className="mb-6 flex items-center gap-2">
          <Terminal size={22} className="text-phosphor" />
          <span className="font-display text-xl font-semibold text-mist-100">
            SOCGPT
          </span>
        </div>
        <p className="mb-6 font-mono text-xs uppercase tracking-wide text-mist-500">
          Analyst sign-in
        </p>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <label className="flex flex-col gap-1.5">
            <span className="text-sm text-mist-300">Email</span>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
              placeholder="you@company.com"
            />
          </label>

          <label className="flex flex-col gap-1.5">
            <span className="text-sm text-mist-300">Password</span>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
              placeholder="••••••••"
            />
          </label>

          {error && (
            <p className="rounded-md border border-signal-critical/30 bg-signal-critical/10 px-3 py-2 text-sm text-signal-critical">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={submitting}
            className="mt-2 rounded-md bg-phosphor px-4 py-2 text-sm font-semibold text-ink-950 transition hover:bg-phosphor-bright disabled:opacity-60"
          >
            {submitting ? "Signing in…" : "Sign in"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-mist-500">
          No account yet?{" "}
          <Link to="/signup" className="text-phosphor hover:underline">
            Create one
          </Link>
        </p>
      </div>
    </div>
  );
}
