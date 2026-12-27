export type UserRole = "admin" | "student";

export interface AuthUser {
  token: string;
  role: UserRole;
  subject: string;
  name: string | null;
}

export interface Book {
  id: number;
  title: string;
  author: string;
  isbn: string;
  category: string;
  quantity: number;
}

export interface BSTSearchStep {
  node_title: string;
  comparison: string;
  direction: "left" | "right" | "found";
}

export interface BSTSearchResult {
  found: boolean;
  available: boolean;
  message: string;
  book: Book | null;
  trace: BSTSearchStep[];
}

export interface BSTNode {
  book: Book;
  left: BSTNode | null;
  right: BSTNode | null;
}

export interface BSTTreeData {
  total_books: number;
  inorder: Book[];
  tree: BSTNode | null;
}

export interface Loan {
  id: number;
  student_id: number;
  university_id: string;
  student_name: string;
  book_id: number;
  book_title: string;
  issued_at: string;
  due_at: string;
  returned_at: string | null;
  fine_amount: number;
  fine_paid: boolean;
  is_overdue: boolean;
  estimated_fine: number;
}

export interface Student {
  id: number;
  university_id: string;
  name: string;
  department: string;
}
