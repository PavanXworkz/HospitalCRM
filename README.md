# 💊 PharmaConnect CRM

An AI-powered Customer Relationship Management system built for pharmaceutical field representatives to log, manage, and analyze their interactions with Healthcare Professionals (HCPs).

---

## 🚀 Features

- **📋 Log Interactions** — Record meetings with doctors, pharmacists, and other HCPs via a structured form
- **🤖 AI-Powered Summaries** — Automatically generates a one-sentence summary of each interaction using LLM (Llama 3.1 via Groq)
- **💬 AI Chat Agent** — Conversational LangGraph agent that can log, edit, search, and summarize interactions using natural language
- **📊 Interaction Dashboard** — View all past HCP interactions in a sortable list
- **📅 Follow-Up Tracker** — Ask the AI agent to list upcoming follow-ups scheduled within the next 7 days
- **🔍 HCP Relationship Summary** — Get an AI-generated summary of your entire history with any HCP

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | REST API server |
| **LangGraph** | Agentic AI workflow orchestration |
| **LangChain + Groq** | LLM integration (Llama 3.1 8B Instant) |
| **MySQL** | Persistent data storage |
| **Python-dotenv** | Environment variable management |

### Frontend
| Technology | Purpose |
|---|---|
| **React 18** | UI framework |
| **Redux Toolkit** | State management |
| **Axios** | HTTP client |
| **Tailwind CSS** | Styling |
| **Vite** | Build tool & dev server |

---

## 📁 Project Structure

```
CRM/
├── backend/
│   ├── main.py            # FastAPI app & REST endpoints
│   ├── agent.py           # LangGraph AI agent & tools
│   ├── requirements.txt   # Python dependencies
│   └── .env               # Environment variables (not committed)
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── App.jsx              # Root component with tab navigation
    │   │   ├── ChatInterface.jsx    # AI chat UI
    │   │   ├── InteractionForm.jsx  # Log new HCP interaction form
    │   │   └── InteractionList.jsx  # View all interactions
    │   ├── store/
    │   │   ├── index.js             # Redux store setup
    │   │   └── interactionsSlice.js # Interactions state slice
    │   ├── main.jsx       # React entry point
    │   └── index.css      # Global styles
    ├── public/
    ├── package.json
    ├── vite.config.js
    └── tailwind.config.js
```

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- MySQL Server
- A [Groq API Key](https://console.groq.com/)

---

### 1. Database Setup

Create the MySQL database and table:

```sql
CREATE DATABASE pharma_crm;

USE pharma_crm;

CREATE TABLE interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hcp_name VARCHAR(255) NOT NULL,
    hcp_type VARCHAR(50) DEFAULT 'doctor',
    date DATE NOT NULL,
    mode VARCHAR(50) DEFAULT 'visit',
    notes TEXT,
    summary TEXT,
    follow_up DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### 2. Backend Setup

```bash
cd backend
```

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=pharma_crm
```

Install dependencies and run:

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

---

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The app will be available at `http://localhost:5173`.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/interactions` | Fetch all HCP interactions |
| `POST` | `/interactions` | Log a new interaction (with AI summary) |
| `PUT` | `/interactions/{id}` | Update an existing interaction |
| `DELETE` | `/interactions/{id}` | Delete an interaction |
| `POST` | `/agent/chat` | Chat with the AI agent |

---

## 🤖 AI Agent Capabilities

The LangGraph agent supports 5 tools that it selects automatically based on your message:

| Tool | What it does |
|---|---|
| `log_interaction` | Logs a new HCP meeting into the database |
| `edit_interaction` | Updates a specific field of an existing record |
| `search_interactions` | Returns the 5 most recent interactions with an HCP |
| `list_upcoming_followups` | Lists follow-ups due within the next 7 days |
| `summarize_hcp` | Generates an AI summary of your history with an HCP |

**Example prompts for the AI chat:**
- *"Log a visit with Dr. Sharma today about the new diabetes trial"*
- *"Search my interactions with Dr. Patel"*
- *"What follow-ups do I have this week?"*
- *"Summarize my relationship with Dr. Mehta"*
- *"Edit interaction #3, change the mode to call"*

---

## 🗒️ HCP Interaction Fields

| Field | Options |
|---|---|
| `hcp_type` | `doctor`, `pharmacist`, `nurse`, `other` |
| `mode` | `visit`, `call`, `email`, `virtual` |
| `date` | `YYYY-MM-DD` format |
| `follow_up` | Optional follow-up date (`YYYY-MM-DD`) |

---

## 🔒 Environment Variables

> **Never commit your `.env` file.** It is already listed in `.gitignore`.

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Your Groq API key |
| `DB_HOST` | MySQL host (default: `localhost`) |
| `DB_PORT` | MySQL port (default: `3306`) |
| `DB_USER` | MySQL username |
| `DB_PASSWORD` | MySQL password |
| `DB_NAME` | MySQL database name |

---

## 📄 License

This project is licensed under the MIT License.
