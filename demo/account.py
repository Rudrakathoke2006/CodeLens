# Evidence fixture only. These dependencies are never imported by the analyzer.
from fastapi import FastAPI
import psycopg
import jwt
import redis

app = FastAPI()

@app.get("/accounts/{id}")
def account(id: int):
    raise NotImplementedError
