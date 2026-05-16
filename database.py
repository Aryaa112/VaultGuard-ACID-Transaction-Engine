import sqlite3

def init_db():
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    # Enable Write-Ahead Logging (WAL) for superior concurrency handling
    cursor.execute("PRAGMA journal_mode=WAL;")
    
    # Accounts Table with a strict CHECK constraint (Consistency)
    cursor.execute('''CREATE TABLE IF NOT EXISTS accounts (
                        id INTEGER PRIMARY KEY,
                        holder TEXT,
                        balance REAL CHECK(balance >= 0))''')
    
    # Append-Only Audit Log (Durability and Transaction History)
    cursor.execute('''CREATE TABLE IF NOT EXISTS audit_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        msg TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    # Seed initial system balances if database is brand new
    cursor.execute("SELECT COUNT(*) FROM accounts")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO accounts VALUES (?, ?, ?)", 
                         [(1, 'Alice', 1000.0), 
                          (2, 'Bob', 500.0),
                          (3, 'Charlie', 300.0)])
    
    conn.commit()
    conn.close()
    print("Database Architecture Initialized with WAL Mode enabled.")

if __name__ == "__main__":
    init_db()