import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router";
import { BookOpen, GraduationCap, ShieldCheck } from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";

const DEMO_STUDENTS = ["UNI-2026-001", "UNI-2026-002", "UNI-2026-003", "UNI-2026-004"];

export function LoginPage() {
  const [tab, setTab] = useState<"student" | "admin">("student");
  const [universityId, setUniversityId] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const { setUser } = useAuth();
  const navigate = useNavigate();

  async function handleStudentSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.studentLogin(universityId);
      setUser({
        token: res.access_token,
        role: "student",
        subject: res.subject,
        name: res.name,
      });
      navigate("/student");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleAdminSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.adminLogin(username, password);
      setUser({
        token: res.access_token,
        role: "admin",
        subject: res.subject,
        name: res.name,
      });
      navigate("/admin");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-shell">
      <div className="login-card">
        <div className="brand-header">
          <div className="brand-icon">
            <BookOpen size={24} />
          </div>
          <div>
            <h1>LibTree</h1>
            <p className="subtitle">BST-Powered Library Management System</p>
          </div>
        </div>

        <div className="tab-switcher" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={tab === "student"}
            className={`tab-btn ${tab === "student" ? "active" : ""}`}
            onClick={() => {
              setTab("student");
              setError(null);
            }}
          >
            <GraduationCap size={16} />
            Student Portal
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={tab === "admin"}
            className={`tab-btn ${tab === "admin" ? "active" : ""}`}
            onClick={() => {
              setTab("admin");
              setError(null);
            }}
          >
            <ShieldCheck size={16} />
            Librarian Admin
          </button>
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        {tab === "student" ? (
          <form onSubmit={handleStudentSubmit} className="form-stack">
            <label className="field">
              <span>University ID</span>
              <input
                type="text"
                placeholder="e.g. UNI-2026-001"
                value={universityId}
                onChange={(e) => setUniversityId(e.target.value)}
                required
              />
            </label>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? "Verifying ID..." : "Sign in as Student"}
            </button>

            <div className="demo-hints">
              <span>Registered Demo IDs:</span>
              <div className="chip-row">
                {DEMO_STUDENTS.map((id) => (
                  <button
                    key={id}
                    type="button"
                    className="chip"
                    onClick={() => setUniversityId(id)}
                  >
                    {id}
                  </button>
                ))}
              </div>
            </div>
          </form>
        ) : (
          <form onSubmit={handleAdminSubmit} className="form-stack">
            <label className="field">
              <span>Admin Username</span>
              <input
                type="text"
                placeholder="admin"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </label>
            <label className="field">
              <span>Password</span>
              <input
                type="password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </label>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? "Authenticating..." : "Sign in as Librarian"}
            </button>
            <div className="demo-hints">
              <span>
                Default credentials: <code>admin</code> / <code>admin123</code>
              </span>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
