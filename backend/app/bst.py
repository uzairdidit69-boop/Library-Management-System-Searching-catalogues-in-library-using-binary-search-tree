from dataclasses import dataclass, field
from typing import Any


@dataclass
class BSTBookPayload:
    id: int
    title: str
    author: str
    isbn: str
    category: str
    quantity: int

    @property
    def key(self) -> str:
        return self.title.strip().lower()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "category": self.category,
            "quantity": self.quantity,
        }


@dataclass
class BSTNode:
    data: BSTBookPayload
    left: "BSTNode | None" = field(default=None, repr=False)
    right: "BSTNode | None" = field(default=None, repr=False)


class BookBST:
    """Binary Search Tree for library book catalogues, keyed by book title (case-insensitive)."""

    def __init__(self) -> None:
        self.root: BSTNode | None = None

    def insert(self, book: BSTBookPayload) -> None:
        """Insert a book into the BST in sorted order of its title."""
        if self.root is None:
            self.root = BSTNode(data=book)
            return

        current = self.root
        key = book.key
        while True:
            if key < current.data.key:
                if current.left is None:
                    current.left = BSTNode(data=book)
                    return
                current = current.left
            elif key > current.data.key:
                if current.right is None:
                    current.right = BSTNode(data=book)
                    return
                current = current.right
            else:
                # Duplicate title key: update payload in-place
                current.data = book
                return

    def search(self, title: str) -> tuple[BSTNode | None, list[dict[str, str]]]:
        """Search for a book by title in the BST.
        Returns (matching_node_or_none, trace_steps).
        """
        target = title.strip().lower()
        trace: list[dict[str, str]] = []
        current = self.root

        while current is not None:
            node_key = current.data.key
            if target == node_key:
                trace.append(
                    {
                        "node_title": current.data.title,
                        "comparison": f'"{title}" == "{current.data.title}"',
                        "direction": "found",
                    }
                )
                return current, trace
            elif target < node_key:
                trace.append(
                    {
                        "node_title": current.data.title,
                        "comparison": f'"{title}" < "{current.data.title}"',
                        "direction": "left",
                    }
                )
                current = current.left
            else:
                trace.append(
                    {
                        "node_title": current.data.title,
                        "comparison": f'"{title}" > "{current.data.title}"',
                        "direction": "right",
                    }
                )
                current = current.right

        return None, trace

    def delete(self, title: str) -> bool:
        """Delete a book by title from the BST. Returns True if deleted."""
        target = title.strip().lower()
        deleted = False

        def _delete(node: BSTNode | None, key: str) -> BSTNode | None:
            nonlocal deleted
            if node is None:
                return None
            if key < node.data.key:
                node.left = _delete(node.left, key)
            elif key > node.data.key:
                node.right = _delete(node.right, key)
            else:
                deleted = True
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                # Node with two children: find inorder successor (smallest in right subtree)
                successor = node.right
                while successor.left is not None:
                    successor = successor.left
                node.data = successor.data
                node.right = _delete(node.right, successor.data.key)
            return node

        self.root = _delete(self.root, target)
        return deleted

    def update(self, old_title: str, updated_book: BSTBookPayload) -> None:
        """Update a book in the BST, re-positioning it if the title changed."""
        if old_title.strip().lower() != updated_book.key:
            self.delete(old_title)
            self.insert(updated_book)
        else:
            node, _ = self.search(old_title)
            if node is not None:
                node.data = updated_book
            else:
                self.insert(updated_book)

    def inorder(self) -> list[dict[str, Any]]:
        """Return all books in sorted alphabetical order via in-order traversal."""
        result: list[dict[str, Any]] = []

        def _inorder(node: BSTNode | None) -> None:
            if node is None:
                return
            _inorder(node.left)
            result.append(node.data.to_dict())
            _inorder(node.right)

        _inorder(self.root)
        return result

    def to_tree_dict(self) -> dict[str, Any] | None:
        """Serialize the BST structure for frontend visualization."""

        def _serialize(node: BSTNode | None) -> dict[str, Any] | None:
            if node is None:
                return None
            return {
                "book": node.data.to_dict(),
                "left": _serialize(node.left),
                "right": _serialize(node.right),
            }

        return _serialize(self.root)
