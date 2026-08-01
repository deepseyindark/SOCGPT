import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Terminal } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export function Signup() {
  const { signup } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("analyst");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await signup(fullName, email, password, role);
      navigate("/dashboard");
    } catch (err: any) {
      setError(
        err.response?.data?.detail ?? "Couldn't create that account. Try a different email."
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
          Create your analyst account
        </p>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <label className="flex flex-col gap-1.5">
            <span className="text-sm text-mist-300">Full name</span>
            <input
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
              placeholder="Jane Doe"
            />
          </label>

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
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
              placeholder="At least 8 characters"
            />
          </label>

          {/* Phase 1 simplification: anyone can self-select a role, including
              admin. Before this goes anywhere real, lock role assignment
              behind an admin-only invite flow instead. */}
          <label className="flex flex-col gap-1.5">
            <span className="text-sm text-mist-300">Role</span>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="rounded-md border border-ink-600 bg-ink-800 px-3 py-2 text-sm text-mist-100 outline-none focus:border-phosphor"
            >
              <option value="analyst">SOC Analyst</option>
              <option value="manager">Manager</option>
              <option value="admin">Admin</option>
            </select>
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
            {submitting ? "Creating account…" : "Create account"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-mist-500">
          Already have an account?{" "}
          <Link to="/login" className="text-phosphor hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
