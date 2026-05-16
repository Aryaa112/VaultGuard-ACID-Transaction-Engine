# VaultGuard-ACID-Transaction-Engine
An enterprise-grade, interactive ACID Transaction Engine and Concurrency Laboratory built with Python, FastAPI, and SQLite (WAL Mode) to simulate, visualize, and defeat high-concurrency race conditions and system failures.

VaultGuard is a production-resilient, three-tier transactional financial ledger built from scratch to demonstrate and stress-test the core principles of **ACID Compliance** (Atomicity, Consistency, Isolation, Durability). 

Equipped with a built-in **Live Concurrency Laboratory**, the system provides real-time dashboard visualizations of multi-threaded race conditions, catastrophic runtime exceptions, automatic structural rollbacks, and pessimistic row/file-level locking.

---

## 🛠️ Tech Stack & Architecture

- **Backend Logic Layer:** Python (FastAPI) — Chosen for lightweight, high-performance asynchronous request handling.
- **Database Engine:** SQLite3 (WAL Mode Enabled) — Serverless engine executing parameterized, injection-safe raw SQL queries.
- **Frontend Dashboard:** Vanilla HTML5, Tailwind CSS, JavaScript (`Promise.all` asynchronous polling network layer).

## 🎯 Live ACID Verification Framework

### 🔴 Atomicity ("All-or-Nothing")
- **Mechanism:** Utilizing comprehensive `TRY / EXCEPT / ROLLBACK` blocks wrapped in explicit `BEGIN TRANSACTION` bounds.
- **Verification Experiment:** Turning on the **"Simulate Server Crash"** module executes a multi-stage transaction that completes a customer debit, modifies memory caches, and intentionally throws a runtime exception *before* initiating the destination credit. The engine intercepts the failure and forces a database rollback, ensuring data never freezes in a corrupt partial state.

### 🟢 Consistency ("Valid State Only")
- **Mechanism:** Enforcing low-level structural database restrictions (`CHECK balance >= 0`) combined with an application-level **Global Ledger Cross-Table Reconciliation Invariant**.
- **Verification Experiment:** Before any ledger mutations proceed, the engine computes a snapshot of the total bank money supply (`SUM(balance)`). Post-transaction, it recalculates the bank's total wealth. If even a fraction of a cent is leaked or created out of thin air, a security breach is raised, and the process is immediately aborted.

### 🔵 Isolation ("No Interference")
- **Mechanism:** Transitioning traditional optimistic locking protocols to aggressive **Pessimistic Data Locks** using `BEGIN IMMEDIATE TRANSACTION`.
- **Verification Experiment:** Clicking **"Launch Custom Double-Spend Attack"** fires parallel network threads via JavaScript at the exact same millisecond. Thread Alpha secures an exclusive reserved lock on the target rows. Thread Beta is safely blocked from reading stale or "dirty" data. Once Alpha releases, Beta reads the newly isolated state, catches an insufficient funds boundary, and safely triggers a fallback.

### 🟡 Durability ("Built to Last")
- **Mechanism:** Deploying **Write-Ahead Logging (WAL Mode)** alongside an independent, autonomous debugging ledger connection.
- **Verification Experiment:** When any structural mutation achieves full verification, an append-only transaction string commits permanently to physical disk blocks inside the `bank.db` binary. If the underlying server hardware instantly loses power or goes offline mid-rollback, an out-of-transaction database channel preserves error forensics permanently.

---

## 🚀 How To Execute The Project

Because this architecture utilizes a serverless database design, it can be executed on any computer instantly without configuring external local database servers (like PostgreSQL or MySQL).

### 1. Clone the Repository
Open your terminal or command prompt and run:
```bash
git clone [https://github.com/your-username/vaultguard.git](https://github.com/your-username/vaultguard.git)
cd vaultguard
2. Install Dependencies
Install the lightweight web and framework requirements:

Bash
pip install fastapi uvicorn
3. Initialize the Database Architecture
Run this script to compile the binary database schema file and seed the initial customer balances automatically:

Bash
python database.py
(You will see a file named bank.db pop up in your folder).

4. Boot the Server Backend Engine
Start the active transactional API worker:

Bash
uvicorn main:app --reload
Keep this terminal window running!

5. Launch the Dashboard
Go to your project folder and simply double-click the index.html file. It will open instantly in any modern browser (Chrome, Firefox, Edge) displaying live telemetry data from your running backend.
