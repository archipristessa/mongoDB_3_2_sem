from fastapi import FastAPI

from routers.recipes import router

app = FastAPI(
    title="Recipe Book API",
    description="Простое API для книги рецептов на FastAPI + MongoDB",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Recipe Book API is running"}