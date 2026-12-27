import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  BookCheck,
  BookOpen,
  GitBranch,
  LogOut,
  RotateCcw,
  Search,
} from "lucide-react";
import { api } from "../api";
import { useAuth } from "../auth";
import { BSTVisualizer } from "../components/BSTVisualizer";
import type { BSTSearchResult, BSTTreeData, Loan } from "../types";

export function StudentDashboard() {
  const { user, logout } = useAuth();
  const [bstData, setBstData] = useState<BSTTreeData | null>(null);
  const [loans, setLoans] = useState<Loan[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResult, setSearchResult] = useState<BSTSearchResult | null>(null);
  const [banner, setBanner] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [loading, setLoading] = useState(true);
  const [busyAction, setBusyAction] = useState(false);

  const loadData = useCallback(async () => {
    if (!user) return;
    try {
      const [treeRes, loansRes] = await Promise.all([api.getBST(), api.myLoans(user)]);
      setBstData(treeRes);
      setLoans(loansRes);
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Failed to load library data",
      });
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  async function handleSearch(e: FormEvent) {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    setBanner(null);
    try {
      const res = await api.searchBST(searchQuery.trim());
      setSearchResult(res);
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Search failed",
      });
    }
  }

  async function handleIssue(title: string) {
    if (!user) return;
    setBusyAction(true);
    setBanner(null);
    try {
      await api.issueBook(title, user);
      setBanner({ type: "success", text: `Issued "${title}" successfully.` });
      await loadData();
      if (searchQuery.trim().toLowerCase() === title.trim().toLowerCase()) {
        const refreshed = await api.searchBST(title);
        setSearchResult(refreshed);
      }
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Could not issue book",
      });
    } finally {
      setBusyAction(false);
    }
  }

  async function handleReturn(loanId: number) {
    if (!user) return;
    setBusyAction(true);
    setBanner(null);
    try {
      const res = await api.returnBook(loanId, user);
      const fineNote =
        res.fine_amount > 0
          ? ` Overdue fine recorded: $${res.fine_amount.toFixed(2)}.`
          : " Returned on time (no fine).";
      setBanner({ type: "success", text: `Returned "${res.book_title}".${fineNote}` });
      await loadData();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Could not return book",
      });
    } finally {
      setBusyAction(false);
    }
  }

  async function handlePayFine(loanId: number) {
    if (!user) return;
    setBusyAction(true);
    try {
      await api.payFine(loanId, user);
      setBanner({ type: "success", text: "Fine marked as paid." });
      await loadData();
    } catch (err) {
      setBanner({
        type: "error",
        text: err instanceof Error ? err.message : "Payment failed",
      });
    } finally {
      setBusyAction(false);
    }
  }

  const activeLoans = loans.filter((l) => !l.returned_at);
  const historyLoans = loans.filter((l) => Boolean(l.returned_at));
  const traceTitles = searchResult?.trace.map((t) => t.node_title) ?? [];

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-left">
          <BookOpen size={22} className="accent-icon" />
          <div>
            <h2>Student Library Portal</h2>
            <span className="muted">
              {user?.name} • ID: <code>{user?.subject}</code>
            </span>
          </div>
        </div>
        <div className="topbar-right">
          <span className="pill">
            Active Loans: <strong>{activeLoans.length} / 2</strong>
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

        {/* BST Book Search */}
        <section className="card">
          <div className="card-header">
            <Search size={18} />
            <h3>Search Book Catalogue (Binary Search Tree)</h3>
          </div>
          <form onSubmit={handleSearch} className="search-row">
            <input
              type="text"
              placeholder="Enter exact book name (e.g. Clean Code, Introduction to Algorithms)..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit" className="btn btn-primary">
              Search BST
            </button>
          </form>

          {searchResult && (
            <div className="search-result-box">
              <div
                className={`alert ${
                  searchResult.available
                    ? "alert-success"
                    : searchResult.found
                      ? "alert-warning"
                      : "alert-error"
                }`}
              >
                <div>
                  <strong>{searchResult.message}</strong>
                  {searchResult.book && (
                    <div className="muted">
                      {searchResult.book.title} by {searchResult.book.author} • Stock:{" "}
                      {searchResult.book.quantity}
                    </div>
                  )}
                </div>
                {searchResult.available && searchResult.book && (
                  <button
                    className="btn btn-primary"
                    disabled={busyAction || activeLoans.length >= 2}
                    onClick={() => handleIssue(searchResult.book!.title)}
                  >
                    Issue Book
                  </button>
                )}
              </div>

              {searchResult.trace.length > 0 && (
                <div className="trace-box">
                  <span className="trace-label">BST Traversal Path ({searchResult.trace.length} comparisons):</span>
                  <div className="trace-steps">
                    {searchResult.trace.map((step, i) => (
                      <span key={i} className={`trace-chip trace-${step.direction}`}>
                        {step.comparison} → {step.direction.toUpperCase()}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </section>

        {/* Active Loans */}
        <section className="card">
          <div className="card-header">
            <BookCheck size={18} />
            <h3>My Issued Books ({activeLoans.length} / 2)</h3>
          </div>
          {loading ? (
            <p className="muted">Loading loans...</p>
          ) : activeLoans.length === 0 ? (
            <p className="muted">You have no books currently issued.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Book Title</th>
                    <th>Issued Date & Time</th>
                    <th>Due Date</th>
                    <th>Status / Fine</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {activeLoans.map((loan) => (
                    <tr key={loan.id}>
                      <td>
                        <strong>{loan.book_title}</strong>
                      </td>
                      <td>{new Date(loan.issued_at).toLocaleString()}</td>
                      <td>{new Date(loan.due_at).toLocaleDateString()}</td>
                      <td>
                        {loan.is_overdue ? (
                          <span className="badge badge-danger">
                            <AlertTriangle size={13} /> Overdue (${loan.estimated_fine.toFixed(2)})
                          </span>
                        ) : (
                          <span className="badge badge-ok">On Time</span>
                        )}
                      </td>
                      <td>
                        <button
                          className="btn btn-secondary"
                          disabled={busyAction}
                          onClick={() => handleReturn(loan.id)}
                        >
                          <RotateCcw size={14} /> Return
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Sorted Catalogue (In-Order Traversal) */}
        <section className="card">
          <div className="card-header">
            <BookOpen size={18} />
            <h3>Sorted Library Catalogue (BST In-Order Traversal)</h3>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Author</th>
                  <th>Category</th>
                  <th>Available Qty</th>
                  <th>Action</th>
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
                        {book.quantity > 0 ? `${book.quantity} in stock` : "Out of stock"}
                      </span>
                    </td>
                    <td>
                      <button
                        className="btn btn-primary btn-sm"
                        disabled={busyAction || book.quantity <= 0 || activeLoans.length >= 2}
                        onClick={() => handleIssue(book.title)}
                      >
                        Issue
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Interactive BST Visualizer */}
        <section className="card">
          <div className="card-header">
            <GitBranch size={18} />
            <h3>Live Binary Search Tree Visualizer (Click a node to search)</h3>
          </div>
          <BSTVisualizer
            tree={bstData?.tree ?? null}
            highlightedTitles={traceTitles}
            onSelectBook={(title) => {
              setSearchQuery(title);
              api.searchBST(title).then(setSearchResult).catch(() => {});
            }}
          />
        </section>

        {/* Returned History & Fines */}
        {historyLoans.length > 0 && (
          <section className="card">
            <div className="card-header">
              <h3>Returned Books & Fine History</h3>
            </div>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Book Title</th>
                    <th>Issued</th>
                    <th>Returned</th>
                    <th>Fine</th>
                    <th>Payment</th>
                  </tr>
                </thead>
                <tbody>
                  {historyLoans.map((loan) => (
                    <tr key={loan.id}>
                      <td>{loan.book_title}</td>
                      <td>{new Date(loan.issued_at).toLocaleDateString()}</td>
                      <td>{loan.returned_at ? new Date(loan.returned_at).toLocaleString() : "-"}</td>
                      <td>${loan.fine_amount.toFixed(2)}</td>
                      <td>
                        {loan.fine_amount === 0 ? (
                          <span className="muted">No fine</span>
                        ) : loan.fine_paid ? (
                          <span className="badge badge-ok">Paid</span>
                        ) : (
                          <button
                            className="btn btn-secondary btn-sm"
                            disabled={busyAction}
                            onClick={() => handlePayFine(loan.id)}
                          >
                            Pay Fine
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
