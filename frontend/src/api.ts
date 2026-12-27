import type {
  AuthUser,
  Book,
  BSTSearchResult,
  BSTTreeData,
  Loan,
  Student,
} from "./types";

const API_BASE = "";

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 204) {
    return undefined as T;
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = (data as { detail?: string }).detail || `Request failed (${res.status})`;
    throw new Error(detail);
  }
  return data as T;
}

export const api = {
  adminLogin: (username: string, password: string) =>
    request<{
      access_token: string;
      role: "admin";
      subject: string;
      name: string | null;
    }>("/api/auth/admin/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  studentLogin: (university_id: string) =>
    request<{
      access_token: string;
      role: "student";
      subject: string;
      name: string | null;
    }>("/api/auth/student/login", {
      method: "POST",
      body: JSON.stringify({ university_id }),
    }),

  listBooks: () => request<Book[]>("/api/books"),

  getBST: () => request<BSTTreeData>("/api/books/bst"),

  searchBST: (title: string) =>
    request<BSTSearchResult>(`/api/books/search?title=${encodeURIComponent(title)}`),

  createBook: (
    payload: { title: string; author: string; isbn: string; category: string; quantity: number },
    user: AuthUser
  ) =>
    request<Book>(
      "/api/books",
      { method: "POST", body: JSON.stringify(payload) },
      user.token
    ),

  updateBook: (
    id: number,
    payload: Partial<{ title: string; author: string; isbn: string; category: string; quantity: number }>,
    user: AuthUser
  ) =>
    request<Book>(
      `/api/books/${id}`,
      { method: "PUT", body: JSON.stringify(payload) },
      user.token
    ),

  deleteBook: (id: number, user: AuthUser) =>
    request<void>(`/api/books/${id}`, { method: "DELETE" }, user.token),

  issueBook: (title: string, user: AuthUser) =>
    request<Loan>(
      "/api/loans/issue",
      { method: "POST", body: JSON.stringify({ title }) },
      user.token
    ),

  returnBook: (loanId: number, user: AuthUser) =>
    request<Loan>(`/api/loans/${loanId}/return`, { method: "POST" }, user.token),

  payFine: (loanId: number, user: AuthUser) =>
    request<Loan>(`/api/loans/${loanId}/pay-fine`, { method: "POST" }, user.token),

  myLoans: (user: AuthUser) => request<Loan[]>("/api/loans/my", {}, user.token),

  allLoans: (user: AuthUser) => request<Loan[]>("/api/loans", {}, user.token),

  listStudents: (user: AuthUser) => request<Student[]>("/api/students", {}, user.token),

  createStudent: (
    payload: { university_id: string; name: string; department: string },
    user: AuthUser
  ) =>
    request<Student>(
      "/api/students",
      { method: "POST", body: JSON.stringify(payload) },
      user.token
    ),

  deleteStudent: (id: number, user: AuthUser) =>
    request<void>(`/api/students/${id}`, { method: "DELETE" }, user.token),
};
