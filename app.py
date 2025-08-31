from fastapi import FastAPI
from routers.recipes import recipes
from fastapi.middleware.cors import CORSMiddleware



app = FastAPI(
    title="Recipe API",
    description="API for managing recipes"
)

origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes)