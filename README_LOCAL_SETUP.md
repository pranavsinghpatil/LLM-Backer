# 🛠️ Comprehensive Setup & Run Guide

This guide provides a detailed, step-by-step walkthrough for setting up and running **LLM-Backer** locally.

---

## 📋 Prerequisites

Before you begin, ensure you have the following:

1.  **Python 3.9+**: Installed and added to your PATH.
2.  **Groq API Key**: Get it from the [Groq Console](https://console.groq.com).
3.  **Supabase Account**: (Optional but recommended for full persistence)
    *   Create a project at [supabase.com](https://supabase.com).
    *   Retrieve your `Project URL` and `Anon Key` from **Project Settings > API**.

---

## 📂 Step 1: Environment Preparation

### 1. Clone & Enter
```bash
git clone https://github.com/pranavsinghpatil/LLM-Backer.git
cd LLM-Backer
```

### 2. Create a Virtual Environment
It is highly recommended to use a virtual environment to keep dependencies clean.

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## ⚙️ Step 2: Configuration

1.  Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
2.  Open `.env` and fill in your keys:
    ```env
    GROQ_API_KEY=gsk_...
    SUPABASE_URL=https://your-project.supabase.co
    SUPABASE_KEY=your-anon-key
    ```

> **Note:** If you leave the Supabase keys blank or invalid, the backend will run in **Fallback Mode**, logging events to the console instead of saving them to the database.

---

## 🗄️ Step 3: Database Initialization (Supabase)

If you are using Supabase, you need to create the necessary tables:

1.  Go to your **Supabase Dashboard**.
2.  Open the **SQL Editor**.
3.  Copy the contents of `setup_db.sql` from the project root.
4.  Run the query to create `sessions` and `event_logs` tables.

---

## 🚀 Step 4: Running the Server

Start the FastAPI backend:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

*   **Frontend**: [http://localhost:8000](http://localhost:8000)
*   **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🧪 Step 5: Testing the Connection

### 1. Via Browser (Recommended)
Open `http://localhost:8000` and click **"Initialize Session"**. You should see a success message.

### 2. Via Manual CLI Client
Run the included test client to chat through the terminal:
```bash
python manual_client.py
```

---

## ⚠️ Troubleshooting

### Port 8000 is Already in Use
If you see an error like `[Errno 10048]`, another process is using port 8000.

**Windows (PowerShell):**
```powershell
# Kill the process using port 8000
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force
```

**macOS/Linux:**
```bash
lsof -i :8000
kill -9 <PID>
```

### "getaddrinfo failed" (Database Connection)
If you see this in the logs, it means your `SUPABASE_URL` is unreachable or incorrect. Check your `.env` settings and internet connection.

---

## 🏗️ Deployment to Leapcell

This project is configured for one-click deployment to Leapcell:
1. Connect your GitHub Repo.
2. Set `GROQ_API_KEY`, `SUPABASE_URL`, and `SUPABASE_KEY` in Leapcell Env variables.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
