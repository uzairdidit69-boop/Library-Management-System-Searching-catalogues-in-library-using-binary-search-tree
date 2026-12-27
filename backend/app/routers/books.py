from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.models import Book
from backend.app.schemas import (
    BookCreate,
    BookOut,
    BookUpdate,
    BSTSearchResponse,
    BSTSearchStep,
    BSTTreeResponse,
)
from backend.app.security import require_admin
from backend.app.services import build_bst_from_db

router = APIRouter(prefix="/api/books", tags=["books"])


@router.get("", response_model=list[BookOut])
async def list_books_sorted(db: AsyncSession = Depends(get_db)):
    """Return all books sorted alphabetically via Binary Search Tree in-order traversal."""
    bst = await build_bst_from_db(db)
    return [BookOut(**b) for b in bst.inorder()]


@router.get("/bst", response_model=BSTTreeResponse)
async def get_bst_structure(db: AsyncSession = Depends(get_db)):
    """Return the full BST tree structure and sorted in-order traversal."""
    bst = await build_bst_from_db(db)
    inorder_list = [BookOut(**b) for b in bst.inorder()]
    return BSTTreeResponse(
        total_books=len(inorder_list),
        inorder=inorder_list,
        tree=bst.to_tree_dict(),
    )


@router.get("/search", response_model=BSTSearchResponse)
async def search_book_in_bst(
    title: str = Query(..., min_length=1, description="Exact book title to search in the BST"),
    db: AsyncSession = Depends(get_db),
):
    """Search for a book by name in the Binary Search Tree."""
    bst = await build_bst_from_db(db)
    node, trace = bst.search(title)
    trace_models = [BSTSearchStep(**step) for step in trace]

    if node is None:
        return BSTSearchResponse(
            found=False,
            available=False,
            message="Book is not available in the library",
            book=None,
            trace=trace_models,
        )

    book_out = BookOut(**node.data.to_dict())
    if node.data.quantity <= 0:
        return BSTSearchResponse(
            found=True,
            available=False,
            message="This book is currently unavailable. Please try after some days.",
            book=book_out,
            trace=trace_models,
        )

    return BSTSearchResponse(
        found=True,
        available=True,
        message="Book is available in the library.",
        book=book_out,
        trace=trace_models,
    )


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
async def create_book(
    payload: BookCreate,
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    clean_title = payload.title.strip()
    existing = await db.execute(
        select(Book).where(func.lower(Book.title) == clean_title.lower())
    )
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'A book titled "{clean_title}" already exists in the catalogue.',
        )

    book = Book(
        title=clean_title,
        author=payload.author.strip() or "Unknown",
        isbn=payload.isbn.strip(),
        category=payload.category.strip() or "General",
        quantity=payload.quantity,
    )
    db.add(book)
    await db.commit()
    await db.refresh(book)

    return BookOut(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        category=book.category,
        quantity=book.quantity,
    )


@router.put("/{book_id}", response_model=BookOut)
async def update_book(
    book_id: int,
    payload: BookUpdate,
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")

    if payload.title is not None:
        clean_title = payload.title.strip()
        conflict = await db.execute(
            select(Book).where(
                func.lower(Book.title) == clean_title.lower(),
                Book.id != book_id,
            )
        )
        if conflict.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'Another book titled "{clean_title}" already exists.',
            )
        book.title = clean_title

    if payload.author is not None:
        book.author = payload.author.strip() or "Unknown"
    if payload.isbn is not None:
        book.isbn = payload.isbn.strip()
    if payload.category is not None:
        book.category = payload.category.strip() or "General"
    if payload.quantity is not None:
        book.quantity = payload.quantity

    await db.commit()
    await db.refresh(book)

    return BookOut(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        category=book.category,
        quantity=book.quantity,
    )


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    _: dict = Depends(require_admin),
):
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")

    await db.delete(book)
    await db.commit()
