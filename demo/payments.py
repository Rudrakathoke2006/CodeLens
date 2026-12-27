"""Static teaching fixture only. No real authentication or database."""
from fastapi import FastAPI, Depends
from pydantic import BaseModel
import decimal

app = FastAPI()

class Payment(BaseModel):
    account_id: int
    cents: int

class Receipt(Payment):
    transfer_id: int

def verify_user():
    raise NotImplementedError

@app.middleware("http")
async def trace_request(request, call_next):
    return await call_next(request)

@app.post("/payments", response_model=Receipt)
def create_payment(payment: Payment, user=Depends(verify_user)):
    return book_transfer(payment)

def book_transfer(payment):
    return write_entry(payment)

def write_entry(payment):
    return db.execute("INSERT INTO transfers (account_id, cents) VALUES (?, ?)", (payment.account_id, payment.cents))
