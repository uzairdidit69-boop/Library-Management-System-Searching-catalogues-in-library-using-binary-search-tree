from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database import AsyncSessionLocal, Base, engine
from backend.app.routers import auth, books, loans, students
from backend.app.seed import seed_initial_data


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        await seed_initial_data(session)
    yield
    await engine.dispose()


app = FastAPI(
    title="Library Management System (BST Catalogue)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(loans.router)
app.include_router(students.router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "library-bst-api"}
