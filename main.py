import os
import logging
import sys
from dotenv import load_dotenv

# 1. טעינת משתני סביבה מהקובץ .env
load_dotenv()

# 2. הגדרת לוגים כדי שנראה מה קורה בזמן אמת
logging.basicConfig(stream=sys.stdout, level=logging.INFO)
logger = logging.getLogger(__name__)

# ספריות ה-AI
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.vector_stores.pinecone import PineconeVectorStore
from pinecone import Pinecone
from llama_index.core import Settings
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI

# הגדרה מפורשת של המודל - זה ה"מפתח" לסנכרון
Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small")
Settings.llm = OpenAI(model="gpt-4o-mini")



def main():
    # טעינת כל המפתחות מה-env
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    cohere_api_key = os.getenv("COHERE_API_KEY")

    # הגדרת המפתח של Cohere במערכת (הכרחי עבור חלק מהמודלים)
    if cohere_api_key:
        os.environ["COHERE_API_KEY"] = cohere_api_key

    index_name = "agent-knowledge-base"

    # בדיקה שהמפתחות נטענו בהצלחה
    if not pinecone_api_key or not openai_api_key:
        print("❌ שגיאה: אחד המפתחות חסר בקובץ ה-.env")
        return

    print("Connecting to Pinecone...")
    try:
        pc = Pinecone(api_key=pinecone_api_key)
        pinecone_index = pc.Index(index_name)
        print("✅ Connected successfully to Pinecone!")
    except Exception as e:
        print(f"❌ Failed to connect to Pinecone: {e}")
        return

    # טעינת מסמכים
    print("Loading documents from ./data ...")
    if not os.path.exists("./data"):
        print("❌ Folder './data' missing!")
        return

    try:
        # הוספנו recursive=True כדי שימצא קבצים בתוך תתי-תיקיות
        documents = SimpleDirectoryReader("./data", recursive=True).load_data()
        print(f"📚 Found {len(documents)} document pages.")
    except Exception as e:
        print(f"❌ Error loading documents: {e}")
        return

    # הגדרת ה-Store וה-Index
    try:
        vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        print("Indexing documents (this might take a minute)...")
        # LlamaIndex ישתמש אוטומטית ב-OPENAI_API_KEY שנטען ב-env
        index = VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context
        )
        print("✅ MISSION ACCOMPLISHED: Knowledge base is live!")

    except Exception as e:
        print(f"❌ Error during indexing: {e}")


if __name__ == "__main__":
    main()