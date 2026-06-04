import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE,
  withCredentials: true,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface User {
  id: string;
  email: string;
  full_name: string | null;
  role: "admin" | "security_analyst" | "viewer";
  is_verified: boolean;
}

export interface Vulnerability {
  id: string;
  category: string;
  title: string;
  description: string;
  severity: string;
  file_path: string;
  line_number: number;
  code_snippet: string | null;
  recommendation: string | null;
  auto_fixable: boolean;
  fixed_code: string | null;
  cwe_id: string | null;
}

export interface Scan {
  id: string;
  project_name: string;
  status: string;
  security_score: number | null;
  score_after_fix: number | null;
  category_scores: Record<string, { weight: number; score: number; issue_count: number }> | null;
  missing_controls: string[] | null;
  file_count: number;
  created_at: string;
  completed_at: string | null;
  vulnerabilities?: Vulnerability[];
}

export interface ScanSummary {
  id: string;
  project_name: string;
  status: string;
  security_score: number | null;
  score_after_fix: number | null;
  file_count: number;
  vulnerability_count?: number;
  created_at: string;
}

export const authApi = {
  register: (data: { email: string; password: string; full_name?: string; role?: string }) =>
    api.post<User>("/auth/register", data),
  login: (email: string, password: string) =>
    api.post<{ access_token: string; user: User }>("/auth/login", { email, password }),
  logout: () => api.post("/auth/logout"),
  me: () => api.get<User>("/auth/me"),
};

export const scansApi = {
  list: () => api.get<ScanSummary[]>("/scans"),
  get: (id: string) => api.get<Scan>(`/scans/${id}`),
  upload: (file: File, projectName: string) => {
    const form = new FormData();
    form.append("file", file);
    form.append("project_name", projectName);
    // Let axios set multipart boundary automatically (manual Content-Type breaks uploads)
    return api.post<ScanSummary>("/scans/upload", form);
  },
  score: (id: string) => api.get(`/scans/${id}/score`),
  exportPdf: (id: string) =>
    api.get(`/scans/${id}/export/pdf`, { responseType: "blob" }),
  exportCsv: (id: string) =>
    api.get(`/scans/${id}/export/csv`, { responseType: "blob" }),
};

export function wsUrl(scanId: string): string {
  const base = API_BASE.replace(/^http/, "ws");
  return `${base}/scans/ws/${scanId}`;
}
