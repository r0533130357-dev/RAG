import os
import asyncio
import gradio as gr
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import VectorStoreIndex

# ייבוא פונקציית ההרצה מהקובץ הקודם
from rag_workflow import run_ai_assistant

load_dotenv()

# משתנה גלובלי לשמירת האינדקס כדי שלא נטען אותו בכל הודעה
global_index = None


def load_index():
    """חיבור ל-Pinecone וטעינת האינדקס הקיים"""
    global global_index
    print("🔗 Connecting to Pinecone...")
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    pinecone_index = pc.Index("agent-knowledge-base")

    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    global_index = VectorStoreIndex.from_vector_store(vector_store)
    print("✅ Index loaded successfully!")


async def chat_interface(message, history):
    """
    פונקציה שמקשרת בין ממשק Gradio ל-Workflow שלנו.
    """
    global global_index
    try:
        # אם האינדקס עדיין לא נטען, נטען אותו
        if global_index is None:
            load_index()

        # שליחת השאלה ל-Workflow עם השאילתה והאינדקס
        # ה-Workflow עכשיו ידע לנתב בין LIST ל-SEARCH
        response = await run_ai_assistant(message, global_index)
        return response
    except Exception as e:
        return f"שגיאה בלתי צפויה: {str(e)}"


# יצירת הממשק הגרפי
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🤖 AI Engineer RAG Assistant")
    gr.Markdown(
        "שאל אותי שאלות על הקבצים שלך. המערכת תבחר אוטומטית בין חיפוש סמנטי (RAG) לשליפת נתונים מובנים (JSON).")

    gr.ChatInterface(
        fn=chat_interface,
        examples=["מה הצבעים של המערכת?", "תן לי רשימה של כל ההחלטות הטכניות", "אילו אזהרות קיימות?"],
        cache_examples=False,
    )

if __name__ == "__main__":
    # טעינת האינדקס מראש כדי לחסוך זמן בתגובה הראשונה
    load_index()

    print("🚀 Gradio interface is starting...")
    demo.launch(share=False)