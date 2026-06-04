import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Shield } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { authApi } from "@/services/api";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [register, setRegister] = useState(false);
  const [error, setError] = useState("");
  const { login } = useAuth();
  const navigate = useNavigate();

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      if (register) {
        await authApi.register({
          email,
          password,
          role: "security_analyst",
        });
        await login(email, password);
      } else {
        await login(email, password);
      }
      navigate("/");
    } catch {
      setError("Authentication failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-charcoal-dark">
      <div className="glass-card w-full max-w-md p-8">
        <div className="flex items-center justify-center gap-2 mb-8">
          <Shield className="w-10 h-10 text-electric" />
          <h1 className="text-2xl font-bold">Sentinel SecureCode</h1>
        </div>
        <form onSubmit={submit} className="space-y-4">
          <input
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-4 py-3 bg-charcoal border border-white/10 rounded-lg"
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-4 py-3 bg-charcoal border border-white/10 rounded-lg"
            required
            minLength={8}
          />
          {error && <p className="text-red-400 text-sm">{error}</p>}
          <button type="submit" className="btn-primary w-full">
            {register ? "Create Account" : "Sign In"}
          </button>
        </form>
        <button
          type="button"
          className="text-sm text-electric mt-4 w-full text-center"
          onClick={() => setRegister(!register)}
        >
          {register ? "Already have an account? Sign in" : "Create security analyst account"}
        </button>
      </div>
    </div>
  );
}
