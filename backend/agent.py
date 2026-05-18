import os
import json
from datetime import date
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated
import operator
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# ── LLM setup ──────────────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
)
#“Here I initialize the language model using Groq with the LLaMA 3 model.
#This model is responsible for understanding user input and deciding which tool to call.”

# ── Database connection ─────────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Xworkzodc@123"),
        database=os.getenv("DB_NAME", "pharma_crm"),
    )
#“This function creates a connection to the MySQL database where all interaction data is stored.”
# ══════════════════════════════════════════════════════════════════
# TOOL 1 — Log a new interaction
# ══════════════════════════════════════════════════════════════════
@tool
def log_interaction(
    hcp_name: str,
    date: str,
    mode: str,
    notes: str,
    hcp_type: str = "doctor",
    follow_up: str = None,
) -> str:
    """Log a new HCP interaction into the CRM database.
    date must be in YYYY-MM-DD format.
    mode can be: visit, call, email, virtual.
    hcp_type can be: doctor, pharmacist, nurse, other.
    """
    # Use LLM to generate a summary before saving
    summary_prompt = f"Summarize this pharma rep meeting note in one sentence: {notes}"
    summary = llm.invoke(summary_prompt).content

    try:
        db = get_db()
        cur = db.cursor()
        cur.execute(
            """INSERT INTO interactions
               (hcp_name, hcp_type, date, mode, notes, summary, follow_up)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (hcp_name, hcp_type, date, mode, notes, summary, follow_up),
        )
        db.commit()
        db.close()
        return (
            f"Successfully logged interaction with {hcp_name} on {date}. "
            f"AI Summary: {summary}"
        )
    except Exception as e:
        return f"Error logging interaction: {str(e)}"

#“This tool logs a new interaction into the database.
#Before saving, it uses the LLM to generate a one-line summary of the notes.”
#“Then it inserts the data into MySQL and returns a confirmation.”

# ══════════════════════════════════════════════════════════════════
# TOOL 2 — Edit an existing interaction
# ══════════════════════════════════════════════════════════════════
@tool
def edit_interaction(
    interaction_id: int,
    field: str,
    value: str,
) -> str:
    """Edit a specific field of an existing interaction by its ID.
    Allowed fields: hcp_name, hcp_type, date, mode, notes, follow_up.
    """
    allowed_fields = {"hcp_name", "hcp_type", "date", "mode", "notes", "follow_up"}
    if field not in allowed_fields:
        return f"Cannot edit '{field}'. Allowed fields are: {', '.join(allowed_fields)}"

    try:
        db = get_db()
        cur = db.cursor()
        cur.execute(
            f"UPDATE interactions SET {field} = %s WHERE id = %s",
            (value, interaction_id),
        )
        db.commit()
        rows_affected = cur.rowcount
        db.close()
        if rows_affected == 0:
            return f"No interaction found with ID {interaction_id}."
        return f"Successfully updated interaction #{interaction_id}: {field} set to '{value}'."
    except Exception as e:
        return f"Error editing interaction: {str(e)}"

#“This tool updates an existing interaction by ID.
#It restricts editable fields for safety and performs an SQL update.”


# ══════════════════════════════════════════════════════════════════
# TOOL 3 — Search interactions by HCP name
# ══════════════════════════════════════════════════════════════════
@tool
def search_interactions(hcp_name: str) -> str:
    """Search past interactions with a specific HCP by their name.
    Returns the 5 most recent interactions.
    """
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute(
            """SELECT id, date, mode, summary, notes
               FROM interactions
               WHERE hcp_name LIKE %s
               ORDER BY date DESC
               LIMIT 5""",
            (f"%{hcp_name}%",),
        )
        rows = cur.fetchall()
        db.close()
        if not rows:
            return f"No interactions found for '{hcp_name}'."
        return json.dumps(rows, default=str)
    except Exception as e:
        return f"Error searching interactions: {str(e)}"

#“This tool searches interactions by doctor name and returns the latest 5 records in JSON format.”
# ══════════════════════════════════════════════════════════════════
# TOOL 4 — List upcoming follow-ups
# ══════════════════════════════════════════════════════════════════
@tool
def list_upcoming_followups() -> str:
    """List all interactions that have a follow-up date
    scheduled within the next 7 days.
    """
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute(
            """SELECT id, hcp_name, date, follow_up, notes
               FROM interactions
               WHERE follow_up BETWEEN CURDATE()
               AND DATE_ADD(CURDATE(), INTERVAL 7 DAY)
               ORDER BY follow_up ASC""",
        )
        rows = cur.fetchall()
        db.close()
        if not rows:
            return "No follow-ups scheduled in the next 7 days."
        return json.dumps(rows, default=str)
    except Exception as e:
        return f"Error fetching follow-ups: {str(e)}"

#“This tool fetches interactions that have follow-up dates within the next 7 days using SQL date filtering.”
# ══════════════════════════════════════════════════════════════════
# TOOL 5 — Summarize relationship with an HCP
# ══════════════════════════════════════════════════════════════════
@tool
def summarize_hcp(hcp_name: str) -> str:
    """Generate an AI-powered summary of the relationship history
    with a specific HCP based on all past interactions.
    """
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute(
            """SELECT date, mode, notes
               FROM interactions
               WHERE hcp_name LIKE %s
               ORDER BY date DESC
               LIMIT 10""",
            (f"%{hcp_name}%",),
        )
        rows = cur.fetchall()
        db.close()

        if not rows:
            return f"No interaction history found for '{hcp_name}'."

        history_text = "\n".join(
            [f"{r['date']} ({r['mode']}): {r['notes']}" for r in rows]
        )
        prompt = (
            f"You are a pharma CRM assistant. Based on these past interactions "
            f"with {hcp_name}, write a brief professional summary of the "
            f"relationship and any key topics discussed:\n\n{history_text}"
        )
        summary = llm.invoke(prompt).content
        return summary

    except Exception as e:
        return f"Error summarizing HCP: {str(e)}"

#“This tool generates an AI-based summary of the relationship with a doctor.
#It collects past interactions and uses the LLM to generate a professional summary.”
# ══════════════════════════════════════════════════════════════════
# LANGGRAPH AGENT SETUP
# ══════════════════════════════════════════════════════════════════
#“LangGraph is used to manage the flow between the LLM and tools.”
#“All tools are registered so the LLM knows what actions it can take.”
# Register all 5 tools
tools = [
    log_interaction,
    edit_interaction,
    search_interactions,
    list_upcoming_followups,
    summarize_hcp,
]

# Bind tools to the LLM so it knows what tools are available
llm_with_tools = llm.bind_tools(tools)

# Tool execution node
tool_node = ToolNode(tools)

#“This stores the conversation history.”
# Agent state — holds the full message history
class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


# System prompt — tells the agent its role
SYSTEM_PROMPT = f"""You are a helpful pharma field rep CRM assistant.
You help log meetings with doctors (HCPs), edit records,
search interaction history, and summarize relationships.
Today's date is {date.today()}.

When a user describes a meeting, always extract:
- HCP name
- Date (default to today if not mentioned)
- Meeting type (visit/call/email/virtual)
- Notes/details

Always confirm what was saved after logging.
Be concise and professional."""


# Node 1 — call the LLM
def call_model(state: AgentState):
    from langchain_core.messages import SystemMessage
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


# Routing logic — go to tools or end
def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("agent", call_model)
graph.add_node("tools", tool_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue)
graph.add_edge("tools", "agent")

# Compile the graph into a runnable app
app_graph = graph.compile()


# ══════════════════════════════════════════════════════════════════
# PUBLIC FUNCTION — called by main.py
# ══════════════════════════════════════════════════════════════════
#“This is the main entry point used by FastAPI.
#It takes user input and history, runs the LangGraph workflow, and returns the final response.”
async def run_agent(user_message: str, history: list) -> str:
    """Entry point called by FastAPI. Takes the user message
    and full conversation history, returns the agent's reply.
    """
    from langchain_core.messages import HumanMessage, AIMessage

    # Rebuild message history
    messages = []
    for h in history:
        if h["role"] == "user":
            messages.append(HumanMessage(content=h["content"]))
        else:
            messages.append(AIMessage(content=h["content"]))

    # Add the new user message
    messages.append(HumanMessage(content=user_message))

    # Run the graph
    result = await app_graph.ainvoke({"messages": messages})

    # Return the final text response
    return result["messages"][-1].content