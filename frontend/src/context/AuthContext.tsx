import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { apiClient } from "../api/client";
import type { User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (
    fullName: string,
    email: string,
    password: string,
    role: string
  ) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("socgpt_token");
    if (!token) {
      setLoading(false);
      return;
    }
    apiClient
      .get<User>("/auth/me")
      .then((res) => setUser(res.data))
      .catch(() => localStorage.removeItem("socgpt_token"))
      .finally(() => setLoading(false));
  }, []);

  async function login(email: string, password: string) {
    // The backend's /auth/login expects OAuth2 form-encoded data,
    // with "username" carrying the email — that's a FastAPI/OAuth2 convention,
    // not a real separate username field.
    const form = new URLSearchParams();
    form.set("username", email);
    form.set("password", password);

    const res = await apiClient.post("/auth/login", form, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    localStorage.setItem("socgpt_token", res.data.access_token);
    setUser(res.data.user);
  }

  async function signup(
    fullName: string,
    email: string,
    password: string,
    role: string
  ) {
    await apiClient.post("/auth/signup", {
      full_name: fullName,
      email,
      password,
      role,
    });
    await login(email, password);
  }

  function logout() {
    localStorage.removeItem("socgpt_token");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}
