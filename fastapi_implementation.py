
# main.py - FastAPI Student-Mentor Matching and Chatbot Platform
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sqlite3
import numpy as np
import tensorflow as tf
from sklearn.metrics.pairwise import cosine_similarity
#from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
import uuid
import os
from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import SystemMessage, HumanMessage
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage



import json
import pickle
from dotenv import load_dotenv
load_dotenv()

# ============== Pydantic Models ==============

class StudentRegistration(BaseModel):
    name: str
    age: int
    college: str
    year: str
    degree: str

class StudentQA(BaseModel):
    student_id: int
    skills: str
    problems: str
    family_status: str
    interests: str
    journey: str
    course_guidance: Optional[str] = None

class MentorRegistration(BaseModel):
    name: str
    college: str
    year: str
    degree: str

class MentorQA(BaseModel):
    mentor_id: int
    skills: str
    guidance: str
    journey: str
    interests: str

class ChatMessage(BaseModel):
 #   thread_id: str
    message: str

class MatchResult(BaseModel):
    mentor_id: int
    mentor_name: str
    similarity_score: float
    matched_criteria: List[str]

# ============== Database Connection ==============


class DatabaseManager:
    def __init__(self, db_path: str = "student_mentor.db"):
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def init_database(self):
        """Initialize database with inline schema creation"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Create tables inline instead of reading from file
            schema_sql = """
            -- Students Table
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                college TEXT,
                year TEXT,
                degree TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Student Responses Table
            CREATE TABLE IF NOT EXISTS student_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                embedding BLOB,
                FOREIGN KEY (student_id) REFERENCES students (id)
            );

            -- Mentors Table
            CREATE TABLE IF NOT EXISTS mentors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                college TEXT,
                year TEXT,
                degree TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Mentor Responses Table
            CREATE TABLE IF NOT EXISTS mentor_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mentor_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                embedding BLOB,
                FOREIGN KEY (mentor_id) REFERENCES mentors (id)
            );

            -- Chat Sessions Table
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id TEXT UNIQUE NOT NULL,
                student_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (id)
            );

            -- Chat Messages Table
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (thread_id) REFERENCES chat_sessions (thread_id)
            );

            -- Matches Table
            CREATE TABLE IF NOT EXISTS student_mentor_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                mentor_id INTEGER,
                similarity_score REAL NOT NULL,
                match_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (mentor_id) REFERENCES mentors (id)
            );
            """

            cursor.executescript(schema_sql)
            conn.commit()
            #logger.info("Database initialized successfully")
# ============== Embedding Service ==============

class EmbeddingService:
    def __init__(self):
        # Initialize TensorFlow model for embeddings
        # Using Universal Sentence Encoder for semantic embeddings
        import tensorflow_hub as hub
        #from progress_monitor import monitor_tensorflow_hub_download
        #monitor = monitor_tensorflow_hub_download()
        self.model = hub.load("https://tfhub.dev/google/universal-sentence-encoder/4")

        #monitor.stop_monitoring()
        # Similarity weights as specified

        self.weights = {
            "interests": 0.4,
            "journey": 0.3, 
            "skills": 0.2,
            "problems": 0.1

        }

    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for a given text"""
        embeddings = self.model([text])
        return embeddings.numpy()[0]

    def calculate_weighted_similarity(self, student_embeddings: Dict[str, np.ndarray], 
                                    mentor_embeddings: Dict[str, np.ndarray]) -> float:
        """Calculate weighted cosine similarity between student and mentor"""
        total_score = 0.0

        for criterion, weight in self.weights.items():
            if criterion in student_embeddings and criterion in mentor_embeddings:
                similarity = cosine_similarity(
                    student_embeddings[criterion].reshape(1, -1),
                    mentor_embeddings[criterion].reshape(1, -1)
                )[0][0]
                total_score += similarity * weight

        return total_score

# ============== Chatbot Service ==============

import os
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState

class ChatbotService:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model="openai/gpt-oss-120b",   
            temperature=0.7,
            streaming=True                     # enable streaming
        )
        self.memory = MemorySaver()
        self.setup_graph()

    def setup_graph(self):
        """Setup LangGraph with memory for chatbot"""
        def chat_node(state: MessagesState):
            # Add system prompt for pretty responses
            system_msg = SystemMessage(content="""
                                       
       You are a professional mentor assistant. Always reply in aesthetic, well-structured plain text.

Use these rules exactly:
📌 Section titles must start with an emoji, on their own line, in UPPERCASE.
🔹 Leave a blank line after each section title.
• Use the bullet character “• ” for each list item, one per line.
— Separate major blocks of text with a line of three dashes: “—”.
🚨 Highlight any formulas in parentheses, e.g. (formula: x² + y² = z²).
❗ End every response with a short motivational summary in a quote block, for example:
> Your final inspiring thought here.
 """

    
            )
            return {"messages": [self.llm.invoke([system_msg] + state["messages"])]}

        builder = StateGraph(MessagesState)
        builder.add_node("chat", chat_node)
        builder.set_entry_point("chat")
        builder.set_finish_point("chat")

        self.graph = builder.compile(checkpointer=self.memory)

    async def chat(self, thread_id: str, message: str) -> str:
        """Process chat message with memory (full response)"""
        config = {"configurable": {"thread_id": thread_id}}

        result = await self.graph.ainvoke(
            {"messages": [HumanMessage(content=message)]},
            config=config
        )
        return result["messages"][-1].content

    async def stream_chat(self, thread_id: str, message: str):
        """Stream AI response token by token"""
        config = {"configurable": {"thread_id": thread_id}}

        async for event in self.graph.astream_events(
            {"messages": [HumanMessage(content=message)]},
            config=config,
            version="v1"
        ):
            if event["event"] == "on_chat_model_stream":
                delta = event["data"]["chunk"].content
                if delta:  
                    yield delta  # send token chunk to frontend


# ============== Main FastAPI Application ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.db_manager = DatabaseManager()
    app.state.embedding_service = EmbeddingService()
    app.state.chatbot_service = ChatbotService()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Student-Mentor Matching and Chatbot Platform",
    description="A FastAPI-based system for matching students with mentors using semantic similarity and providing chatbot guidance",
    version="1.0.0",
    lifespan=lifespan
)
# Allow frontend requests during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Serve static assets
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

# Serve main HTML at root
@app.get("/")
async def read_index():
    return FileResponse("frontend/index.html")


# ============== Student Endpoints ==============

@app.post("/student/register")
async def register_student(student: StudentRegistration):
    """Register a new student"""
    db_manager = app.state.db_manager

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO students (name, age, college, year, degree) 
               VALUES (?, ?, ?, ?, ?)""",
            (student.name, student.age, student.college, student.year, student.degree)
        )
        student_id = cursor.lastrowid
        conn.commit()

    return {"student_id": student_id, "message": "Student registered successfully"}

@app.post("/student/submit")
async def submit_student_qa(qa_data: StudentQA):
    """Submit student Q&A responses with embedding generation"""
    db_manager = app.state.db_manager
    embedding_service = app.state.embedding_service

    # Generate embeddings for each response
    embeddings = {
        "skills": embedding_service.generate_embedding(qa_data.skills),
        "problems": embedding_service.generate_embedding(qa_data.problems),
        "interests": embedding_service.generate_embedding(qa_data.interests),
        "journey": embedding_service.generate_embedding(qa_data.journey)
    }

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()

        # Store each Q&A with its embedding
        questions = [
            ("What are the things you are good at?", qa_data.skills, embeddings["skills"]),
            ("Problems you are currently facing?", qa_data.problems, embeddings["problems"]),
            ("What are your interests?", qa_data.interests, embeddings["interests"]),
            ("Describe your journey so far", qa_data.journey, embeddings["journey"])
        ]

        for question, answer, embedding in questions:
            cursor.execute(
                """INSERT INTO student_responses (student_id, question, answer, embedding)
                   VALUES (?, ?, ?, ?)""",
                (qa_data.student_id, question, answer, pickle.dumps(embedding))
            )

        conn.commit()

    return {"message": "Student Q&A submitted and embeddings generated"}

@app.get("/student/history/{thread_id}")
async def get_student_history(thread_id: str):
    """Retrieve student chat history"""
    db_manager = app.state.db_manager

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT role, content, timestamp FROM chat_messages 
               WHERE thread_id = ? ORDER BY timestamp""",
            (thread_id,)
        )
        messages = cursor.fetchall()

    return {
        "thread_id": thread_id,
        "messages": [
            {"role": msg[0], "content": msg[1], "timestamp": msg[2]}
            for msg in messages
        ]
    }

@app.post("/student/match")
async def match_student_with_mentors(student_id: int) -> List[MatchResult]:
    """Find top 5 mentor matches for a student"""
    db_manager = app.state.db_manager
    embedding_service = app.state.embedding_service

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()

        # Get student embeddings
        cursor.execute(
            """SELECT question, embedding FROM student_responses 
               WHERE student_id = ?""",
            (student_id,)
        )
        student_data = cursor.fetchall()

        student_embeddings = {}
        for question, embedding_blob in student_data:
            if "good at" in question:
                student_embeddings["skills"] = pickle.loads(embedding_blob)
            elif "problems" in question.lower():
                student_embeddings["problems"] = pickle.loads(embedding_blob)
            elif "interests" in question.lower():
                student_embeddings["interests"] = pickle.loads(embedding_blob)
            elif "journey" in question.lower():
                student_embeddings["journey"] = pickle.loads(embedding_blob)

        # Get all mentors and their embeddings
        cursor.execute(
            """SELECT DISTINCT m.id, m.name, mr.question, mr.embedding 
               FROM mentors m
               JOIN mentor_responses mr ON m.id = mr.mentor_id"""
        )
        mentor_data = cursor.fetchall()

        # Group mentor data
        mentors = {}
        for mentor_id, mentor_name, question, embedding_blob in mentor_data:
            if mentor_id not in mentors:
                mentors[mentor_id] = {"name": mentor_name, "embeddings": {}}

            if "skills" in question.lower():
                mentors[mentor_id]["embeddings"]["skills"] = pickle.loads(embedding_blob)
            elif "guidance" in question.lower():
                mentors[mentor_id]["embeddings"]["problems"] = pickle.loads(embedding_blob)
            elif "interests" in question.lower():
                mentors[mentor_id]["embeddings"]["interests"] = pickle.loads(embedding_blob)
            elif "journey" in question.lower():
                mentors[mentor_id]["embeddings"]["journey"] = pickle.loads(embedding_blob)

        # Calculate similarity scores
        matches = []
        for mentor_id, mentor_info in mentors.items():
            similarity_score = embedding_service.calculate_weighted_similarity(
                student_embeddings, mentor_info["embeddings"]
            )

            matches.append(MatchResult(
                mentor_id=mentor_id,
                mentor_name=mentor_info["name"],
                similarity_score=similarity_score,
                matched_criteria=list(mentor_info["embeddings"].keys())
            ))

        # Sort by similarity score and return top 5
        matches.sort(key=lambda x: x.similarity_score, reverse=True)

        # Store matches in database
        for match in matches[:5]:
            cursor.execute(
                """INSERT INTO student_mentor_matches (student_id, mentor_id, similarity_score)
                   VALUES (?, ?, ?)""",
                (student_id, match.mentor_id, match.similarity_score)
            )
        conn.commit()

        return matches[:5]

# ============== Mentor Endpoints ==============

@app.post("/mentor/register")
async def register_mentor(mentor: MentorRegistration):
    """Register a new mentor"""
    db_manager = app.state.db_manager

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO mentors (name, college, year, degree)
               VALUES (?, ?, ?, ?)""",
            (mentor.name, mentor.college, mentor.year, mentor.degree)
        )
        mentor_id = cursor.lastrowid
        conn.commit()

    return {"mentor_id": mentor_id, "message": "Mentor registered successfully"}

@app.post("/mentor/submit")
async def submit_mentor_qa(qa_data: MentorQA):
    """Submit mentor Q&A responses with embedding generation"""
    db_manager = app.state.db_manager
    embedding_service = app.state.embedding_service

    # Generate embeddings
    embeddings = {
        "skills": embedding_service.generate_embedding(qa_data.skills),
        "guidance": embedding_service.generate_embedding(qa_data.guidance),
        "interests": embedding_service.generate_embedding(qa_data.interests),
        "journey": embedding_service.generate_embedding(qa_data.journey)
    }

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()

        questions = [
            ("What are the skills you are good at?", qa_data.skills, embeddings["skills"]),
            ("What guidance can you provide?", qa_data.guidance, embeddings["guidance"]),
            ("What are your interests?", qa_data.interests, embeddings["interests"]),
            ("Describe your journey", qa_data.journey, embeddings["journey"])
        ]

        for question, answer, embedding in questions:
            cursor.execute(
                """INSERT INTO mentor_responses (mentor_id, question, answer, embedding)
                   VALUES (?, ?, ?, ?)""",
                (qa_data.mentor_id, question, answer, pickle.dumps(embedding))
            )

        conn.commit()

    return {"message": "Mentor Q&A submitted and embeddings generated"}

# ============== Chat Endpoints ==============

@app.post("/chat/start")
async def start_chat_session(student_id: int):
    """Start a new chat session"""
    thread_id = str(uuid.uuid4())
    db_manager = app.state.db_manager

    with db_manager.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO chat_sessions (thread_id, student_id)
               VALUES (?, ?)""",
            (thread_id, student_id)
        )
        conn.commit()

    return {"thread_id": thread_id, "message": "Chat session started"}

from fastapi.responses import StreamingResponse

from fastapi.responses import StreamingResponse
from fastapi import Query

@app.get("/chat/continue/{thread_id}")
async def continue_chat_stream(thread_id: str, message: str = Query(...)):
    """Stream assistant response in real-time"""
    chatbot_service = app.state.chatbot_service
    db_manager = app.state.db_manager

    async def event_generator():
        full_response = ""
        async for token in chatbot_service.stream_chat(thread_id, message):
            full_response += token
            yield f"data: {token}\n\n"

        # Save conversation in DB after stream ends
        with db_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO chat_messages (thread_id, role, content) VALUES (?, ?, ?)",
                (thread_id, "user", message),
            )
            cursor.execute(
                "INSERT INTO chat_messages (thread_id, role, content) VALUES (?, ?, ?)",
                (thread_id, "assistant", full_response),
            )
            cursor.execute(
                "UPDATE chat_sessions SET last_activity = CURRENT_TIMESTAMP WHERE thread_id = ?",
                (thread_id,),
            )
            conn.commit()

    return StreamingResponse(event_generator(), media_type="text/event-stream")





# ============== Health Check ==============

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Student-Mentor Matching Platform"}





if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
