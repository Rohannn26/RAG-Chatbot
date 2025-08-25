import sqlite3
import streamlit as st
from rag_pipe import RAG

# Database file path
DATABASE_PATH = "D:\chatbot draft 3\local-rag-master\employee_data2.db"

# Function to validate login credentials using the database
def validate_login(username, password):
    """Check the username and password against the database and retrieve role, name, and department."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Fetch role, name, and department
    cursor.execute(
        "SELECT role, name, department FROM employee WHERE employee_id = ? AND password = ?",
        (username, password)
    )
    result = cursor.fetchone()

    conn.close()
    if result:
        return {"role": result[0], "name": result[1], "department": result[2]}
    return None

# Basic page config
st.set_page_config(page_title="Company Knowledge Assistant", layout="centered")

# Set the path to your company documents here
COMPANY_DOCUMENT_PATH = "D:/local-rag-master/local-rag-master/gbs_employee_handbook.pdf"
DEFAULT_MAX_TOKENS = 100

# Initialize session state
if "assistant" not in st.session_state:
    st.session_state["assistant"] = None

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "max_tokens" not in st.session_state:
    st.session_state["max_tokens"] = DEFAULT_MAX_TOKENS

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if "user_info" not in st.session_state:
    st.session_state["user_info"] = None

# Login Page
if not st.session_state["logged_in"]:
    st.title("Login")
    username = st.text_input("Employee ID")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        user_info = validate_login(username, password)
        if user_info:
            st.success("Login successful! Redirecting...")
            st.session_state["logged_in"] = True
            st.session_state["user_info"] = user_info
            st.experimental_rerun()  # Refresh the app to show the main page
        else:
            st.error("Invalid Employee ID or Password")
else:
    # Initialize RAG system
    def load_rag():
        if st.session_state["assistant"] is None:
            with st.spinner("Initializing system (this may take a moment)..."):
                try:
                    st.session_state["assistant"] = RAG(document_path=COMPANY_DOCUMENT_PATH)
                    return True
                except Exception as e:
                    st.error(f"Error initializing: {e}")
                    return False
        return True

    # Main app layout - simple chat interface
    st.title("HRMS Chatbot")
    user_info = st.session_state["user_info"]
    name = user_info["name"] if user_info and user_info["name"] else "Employee"
    department = user_info["department"] if user_info and user_info["department"] else "Department"
    st.subheader(f"Welcome, {name} ({department})")

    # Sidebar for basic settings
    with st.sidebar:
        st.markdown("---")
        if st.button("Clear Chat History"):
            st.session_state["messages"] = []
            st.experimental_rerun()
        
        if st.button("Logout"):
            st.session_state["logged_in"] = False
            st.session_state["assistant"] = None
            st.session_state["user_info"] = None
            st.experimental_rerun()

    # Initialize RAG system
    system_ready = load_rag()

    if system_ready:
        # Display chat history
        for message in st.session_state["messages"]:
            with st.chat_message(message["role"]):
                st.write(message["content"])
                
        # Get user input
        if prompt := st.chat_input("Ask a question about company policies or procedures..."):
            # Add user message to history
            st.session_state["messages"].append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.write(prompt)
                
            # Generate and display response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = st.session_state["assistant"].ask(prompt)
                    st.write(response)
                    
            # Add assistant response to history
            st.session_state["messages"].append({"role": "assistant", "content": response})
    else:
        st.error("Failed to initialize the system. Please contact IT support.")
