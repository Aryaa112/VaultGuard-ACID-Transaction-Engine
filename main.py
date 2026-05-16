from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from pydantic import BaseModel
import time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class DynamicTransferRequest(BaseModel):
    from_id: int
    to_id: int
    amount: float
    simulate_crash: bool = False
    is_parallel_test: bool = False

def get_total_bank_balance(cursor):
    cursor.execute("SELECT SUM(balance) FROM accounts")
    return cursor.fetchone()[0]

@app.post("/transfer")
def dynamic_transfer(req: DynamicTransferRequest):
    if req.from_id == req.to_id:
        raise HTTPException(status_code=400, detail="Sender and Receiver cannot be the same account.")
        
    retry_attempts = 3
    backoff_delay = 0.05
    
    while retry_attempts > 0:
        conn = sqlite3.connect('bank.db', timeout=5)
        cursor = conn.cursor()
        try:
            initial_total = get_total_bank_balance(cursor)

            # PESSIMISTIC CONCURRENCY LOCK
            cursor.execute("BEGIN IMMEDIATE TRANSACTION")

            if req.is_parallel_test:
                time.sleep(0.1)  # Micro-delay to force a perfect race condition overlap

            # Fetch sender balance securely using parameterized queries
            cursor.execute("SELECT balance, holder FROM accounts WHERE id = ?", (req.from_id,))
            sender = cursor.fetchone()
            if not sender:
                raise ValueError("Sender account invalid.")
            
            sender_balance, sender_name = sender[0], sender[1]

            cursor.execute("SELECT holder FROM accounts WHERE id = ?", (req.to_id,))
            receiver = cursor.fetchone()
            if not receiver:
                raise ValueError("Receiver account invalid.")
            
            receiver_name = receiver[0]

            cursor.execute("INSERT INTO audit_logs (msg) VALUES (?)", 
                           (f"STAGE 1: Routing ${req.amount} from {sender_name} (ID: {req.from_id}) ➔ {receiver_name} (ID: {req.to_id})",))

            if sender_balance < req.amount:
                raise ValueError(f"Insufficient funds in {sender_name}'s account.")

            # Step A: Debit Sender
            cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (req.amount, req.from_id))
            
            # Step B: System Crash Interception
            if req.simulate_crash:
                raise RuntimeError("CRASH SIMULATION: System failure mid-flight.")

            # Step C: Credit Receiver
            cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (req.amount, req.to_id))

            # System Level Consistency Reconciliation
            if get_total_bank_balance(cursor) != initial_total:
                raise SecurityError("CONSISTENCY INVARIANT VIOLATION: Ledger mismatch.")

            cursor.execute("INSERT INTO audit_logs (msg) VALUES (?)", 
                           (f"STAGE 2: Success. Moved ${req.amount} from {sender_name} ➔ {receiver_name}",))
            
            conn.commit()
            return {"status": "Success", "message": "Transaction verified and written to ledger."}

        except sqlite3.OperationalError as e:
            if "locked" in str(e).lower():
                conn.rollback()
                retry_attempts -= 1
                time.sleep(backoff_delay)
                backoff_delay *= 2
                if retry_attempts == 0:
                    raise HTTPException(status_code=503, detail="Database busy under heavy concurrent load.")
            else:
                conn.rollback()
                raise HTTPException(status_code=400, detail=str(e))
                
        except Exception as e:
            conn.rollback()
            log_conn = sqlite3.connect('bank.db')
            log_cursor = log_conn.cursor()
            log_cursor.execute("INSERT INTO audit_logs (msg) VALUES (?)", (f"ROLLBACK TRIGGERED: {str(e)}",))
            log_conn.commit()
            log_conn.close()
            raise HTTPException(status_code=400, detail=f"ACID Engine Rollback: {str(e)}")
        finally:
            conn.close()

@app.get("/accounts")
def get_accounts():
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM accounts")
    accounts = [{"id": r[0], "name": r[1], "balance": r[2]} for r in cursor.fetchall()]
    cursor.execute("SELECT msg, timestamp FROM audit_logs ORDER BY id DESC LIMIT 6")
    logs = [{"msg": r[0], "time": r[1]} for r in cursor.fetchall()]
    conn.close()
    return {"accounts": accounts, "logs": logs}