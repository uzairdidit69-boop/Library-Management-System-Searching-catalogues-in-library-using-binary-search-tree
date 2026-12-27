import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  BookPlus,
  GitBranch,
  LogOut,
  Pencil,
  ShieldCheck,
  Trash2,
  UserPlus,
  Users,
} from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";
import { BSTVisualizer } from "../components/BSTVisualizer";
import type { Book, BSTTreeData, Loan, Student } from "../types";

export function AdminDashboard() {
  const { user, logout } = useAuth();
  const [bstData, setBstData] = useState<BSTTreeData | null>(null);
  const [loans, setLoans] = useState<Loan[]>([]);
  const [students, setStudents] = useState<Student[]>([]);
  const [banner, setBanner] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // Add book form
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [isbn, setIsbn] = useState("");
  const [category, setCategory] = useState("Computer Science");
  const [quantity, setQuantity] = useState(1);

  // Edit book state
  const [editingBook, setEditingBook] = useState<Book | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editQty, setEditQty] = useState(0);

  // Add student form
  const [stuId, setStuId] = useState("");
  const [stuName, setStuName] = useState("");
  const [stuDept, setStuDept] = useState("Computer Science");

  const loadAll = useCallback(async () => {
    if (!user) return;
    try {
      const [treeRes, loansRes, stuRes] = await Promise.all([
        api.getBST(),
        api.allLoans(user),
        api.listStudents(user),
      ]);
      setBstData(treeRes);
      setLoans(loansRes);
      setStudents(stuRes);
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to load admin data",
      });
    }
  }, [user]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  async function handleAddBook(e: FormEvent) {
    e.preventDefault();
    if (!user) return;
    setBanner(null);
    try {
      await api.createBook({ title, author, isbn, category, quantity }, user);
      setTitle("");
      setAuthor("");
      setIsbn("");
      setQuantity(1);
      setBanner({ type: "success", text: `Added "${title}" to catalogue & BST.` });
      await loadAll();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to add book",
      });
    }
  }

  async function handleSaveEdit(e: FormEvent) {
    e.preventDefault();
    if (!user || !editingBook) return;
    setBanner(null);
    try {
      await api.updateBook(
        editingBook.id,
        { title: editTitle, quantity: editQty },
        user
      );
      setEditingBook(null);
      setBanner({ type: "success", text: "Book updated and BST re-indexed." });
      await loadAll();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to update book",
      });
    }
  }

  async function handleDeleteBook(book: Book) {
    if (!user) return;
    setBanner(null);
    try {
      await api.deleteBook(book.id, user);
      setBanner({ type: "success", text: `Deleted "${book.title}" from catalogue & BST.` });
      await loadAll();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to delete book",
      });
    }
  }

  async function handleAddStudent(e: FormEvent) {
    e.preventDefault();
    if (!user) return;
    setBanner(null);
    try {
      await api.createStudent(
        { university_id: stuId, name: stuName, department: stuDept },
        user
      );
      setStuId("");
      setStuName("");
      setBanner({ type: "success", text: `Registered student ID "${stuId}".` });
      await loadAll();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to register student",
      });
    }
  }

  async function handleDeleteStudent(student: Student) {
    if (!user) return;
    try {
      await api.deleteStudent(student.id, user);
      setBanner({ type: "success", text: `Removed student ${student.university_id}.` });
      await loadAll();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to remove student",
      });
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-left">
          <ShieldCheck size={22} className="accent-icon" />
          <div>
            <h2>Librarian Admin Console</h2>
            <span className="muted">
              Signed in as <code>{user?.subject}</code>
            </span>
          </div>
        </div>
        <div className="topbar-right">
          <span className="pill">
            Books in BST: <strong>{bstData?.total_books ?? 0}</strong>
          </span>
          <span className="pill">
            Active Loans: <strong>{loans.filter((l) => !l.returned_at).length}</strong>
          </span>
          <button className="btn btn-ghost" onClick={logout}>
            <LogOut size={16} /> Sign Out
          </button>
        </div>
      </header>

      <main className="main-grid">
        {banner && (
          <div className={`alert ${banner.type === "success" ? "alert-success" : "alert-error"}`}>
            {banner.text}
          </div>
        )}

        {/* Add Book */}
        <section className="card">
          <div className="card-header">
            <BookPlus size={18} />
            <h3>Add New Book to BST Catalogue</h3>
          </div>
          <form onSubmit={handleAddBook} className="form-grid">
            <label className="field">
              <span>Book Name (BST Key)</span>
              <input
                type="text"
                placeholder="e.g. Compilers"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
              />
            </label>
            <label className="field">
              <span>Author</span>
              <input
                type="text"
                placeholder="Author name"
                value={author}
                onChange={(e) => setAuthor(e.target.value)}
              />
            </label>
            <label className="field">
              <span>ISBN</span>
              <input
                type="text"
                placeholder="978-..."
                value={isbn}
                onChange={(e) => setIsbn(e.target.value)}
              />
            </label>
            <label className="field">
              <span>Category</span>
              <input
                type="text"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              />
            </label>
            <label className="field">
              <span>Quantity</span>
              <input
                type="number"
                min={0}
                value={quantity}
                onChange={(e) => setQuantity(Number(e.target.value))}
                required
              />
            </label>
            <div className="form-actions">
              <button type="submit" className="btn btn-primary">
                Add Book
              </button>
            </div>
          </form>
        </section>

        {/* Edit Book Modal / Inline Panel */}
        {editingBook && (
          <section className="card card-highlight">
            <div className="card-header">
              <Pencil size={18} />
              <h3>Update Book: {editingBook.title}</h3>
            </div>
            <form onSubmit={handleSaveEdit} className="form-grid">
              <label className="field">
                <span>Book Name</span>
                <input
                  type="text"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  required
                />
              </label>
              <label className="field">
                <span>Quantity</span>
                <input
                  type="number"
                  min={0}
                  value={editQty}
                  onChange={(e) => setEditQty(Number(e.target.value))}
                  required
                />
              </label>
              <div className="form-actions">
                <button type="submit" className="btn btn-primary">
                  Save Changes
                </button>
                <button
                  type="button"
                  className="btn btn-ghost"
                  onClick={() => setEditingBook(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </section>
        )}

        {/* Manage Books Table */}
        <section className="card">
          <div className="card-header">
            <h3>Manage Books (Sorted by BST In-Order Traversal)</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Author</th>
                  <th>Category</th>
                  <th>Quantity</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {(bstData?.inorder ?? []).map((book) => (
                  <tr key={book.id}>
                    <td>
                      <strong>{book.title}</strong>
                    </td>
                    <td>{book.author}</td>
                    <td>{book.category}</td>
                    <td>
                      <span className={`badge ${book.quantity > 0 ? "badge-ok" : "badge-danger"}`}>
                        {book.quantity}
                      </span>
                    </td>
                    <td className="action-cell">
                      <button
                        className="btn btn-secondary btn-sm"
                        onClick={() => {
                          setEditingBook(book);
                          setEditTitle(book.title);
                          setEditQty(book.quantity);
                        }}
                      >
                        <Pencil size={13} /> Edit
                      </button>
                      <button
                        className="btn btn-danger btn-sm"
                        onClick={() => handleDeleteBook(book)}
                      >
                        <Trash2 size={13} /> Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Live BST Visualizer */}
        <section className="card">
          <div className="card-header">
            <GitBranch size={18} />
            <h3>Live Binary Search Tree Structure</h3>
          </div>
          <BSTVisualizer tree={bstData?.tree ?? null} />
        </section>

        {/* Registered Students */}
        <section className="card">
          <div className="card-header">
            <Users size={18} />
            <h3>Registered Student University IDs</h3>
          </div>
          <form onSubmit={handleAddStudent} className="form-grid" style={{ marginBottom: "1rem" }}>
            <label className="field">
              <span>University ID</span>
              <input
                type="text"
                placeholder="UNI-2026-005"
                value={stuId}
                onChange={(e) => setStuId(e.target.value)}
                required
              />
            </label>
            <label className="field">
              <span>Student Name</span>
              <input
                type="text"
                placeholder="Full name"
                value={stuName}
                onChange={(e) => setStuName(e.target.value)}
                required
              />
            </label>
            <label className="field">
              <span>Department</span>
              <input
                type="text"
                value={stuDept}
                onChange={(e) => setStuDept(e.target.value)}
              />
            </label>
            <div className="form-actions">
              <button type="submit" className="btn btn-primary">
                <UserPlus size={15} /> Register Student
              </button>
            </div>
          </form>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>University ID</th>
                  <th>Name</th>
                  <th>Department</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id}>
                    <td>
                      <code>{s.university_id}</code>
                    </td>
                    <td>{s.name}</td>
                    <td>{s.department}</td>
                    <td>
                      <button
                        className="btn btn-danger btn-sm"
                        onClick={() => handleDeleteStudent(s)}
                      >
                        <Trash2 size={13} /> Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* All Loans */}
        <section className="card">
          <div className="card-header">
            <h3>All Issued & Returned Books</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Student</th>
                  <th>Book</th>
                  <th>Issued At</th>
                  <th>Due At</th>
                  <th>Returned At</th>
                  <th>Fine</th>
                </tr>
              </thead>
              <tbody>
                {loans.map((loan) => (
                  <tr key={loan.id}>
                    <td>
                      {loan.student_name} (<code>{loan.university_id}</code>)
                    </td>
                    <td>{loan.book_title}</td>
                    <td>{new Date(loan.issued_at).toLocaleString()}</td>
                    <td>{new Date(loan.due_at).toLocaleDateString()}</td>
                    <td>
                      {loan.returned_at ? (
                        new Date(loan.returned_at).toLocaleString()
                      ) : (
                        <span className="badge badge-warning">Active</span>
                      )}
                    </td>
                    <td>
                      ${loan.fine_amount.toFixed(2)}{" "}
                      {loan.fine_amount > 0 && (
                        <span className={`badge ${loan.fine_paid ? "badge-ok" : "badge-danger"}`}>
                          {loan.fine_paid ? "Paid" : "Unpaid"}
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}
