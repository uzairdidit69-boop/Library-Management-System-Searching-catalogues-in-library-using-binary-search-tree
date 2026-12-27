from backend.app.bst import BookBST, BSTBookPayload


def _book(bid: int, title: str, qty: int = 1) -> BSTBookPayload:
    return BSTBookPayload(
        id=bid,
        title=title,
        author="Author",
        isbn="000",
        category="CS",
        quantity=qty,
    )


def test_bst_insert_inorder_and_search():
    bst = BookBST()
    bst.insert(_book(1, "Operating System Concepts", 2))
    bst.insert(_book(2, "Algorithms", 5))
    bst.insert(_book(3, "Clean Code", 0))
    bst.insert(_book(4, "System Design", 3))

    titles = [b["title"] for b in bst.inorder()]
    assert titles == [
        "Algorithms",
        "Clean Code",
        "Operating System Concepts",
        "System Design",
    ]

    node, trace = bst.search("clean code")
    assert node is not None
    assert node.data.quantity == 0
    assert trace[-1]["direction"] == "found"

    missing, miss_trace = bst.search("Nonexistent Book")
    assert missing is None
    assert len(miss_trace) > 0


def test_bst_update_and_delete():
    bst = BookBST()
    bst.insert(_book(1, "Moby Dick", 2))
    bst.insert(_book(2, "Algorithms", 4))
    bst.insert(_book(3, "Zebra Guide", 1))

    bst.update("Moby Dick", _book(1, "A Tale of Two Cities", 6))
    titles = [b["title"] for b in bst.inorder()]
    assert titles == ["A Tale of Two Cities", "Algorithms", "Zebra Guide"]

    assert bst.delete("Algorithms") is True
    assert bst.delete("Does Not Exist") is False
    assert [b["title"] for b in bst.inorder()] == ["A Tale of Two Cities", "Zebra Guide"]
