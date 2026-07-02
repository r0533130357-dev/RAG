import os
import json
from typing import Any, List, Optional
from dotenv import load_dotenv

from llama_index.core.workflow import Workflow, StartEvent, StopEvent, step, Context, Event
from llama_index.core import Settings
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.postprocessor.cohere_rerank import CohereRerank
from llama_index.core.schema import NodeWithScore

load_dotenv()

# הגדרות מודלים
Settings.llm = OpenAI(model="gpt-4o-mini")
Settings.embed_model = OpenAIEmbedding(model="text-embedding-3-small")


# הגדרת אירועים (Events) למעבר בין שלבים
class RetrievalEvent(Event):
    query: str
    nodes: List[NodeWithScore]


class StructuredDataEvent(Event):
    query: str


class SynthesisEvent(Event):
    query: str
    nodes: List[NodeWithScore]
    structured_context: Optional[str] = None


class RAGWorkflow(Workflow):

    @step
    async def route_query(self, ctx: Context, ev: StartEvent) -> RetrievalEvent | StructuredDataEvent:
        query = ev.get("query")
        index = ev.get("index")

        if not query or not index:
            return StopEvent(result="שגיאה: חסר אינדקס או שאילתה")

        # ה-Router מחליט: האם זו שאלה לרשימה/סיכום או לחיפוש ספציפי
        decision_prompt = f"""
        נתח את השאילתה: "{query}"
        קבע האם המשתמש מחפש:
        1. LIST: רשימה מלאה, ריכוז החלטות, כל הכללים או כל האזהרות (דורש Structured Data).
        2. SEARCH: מידע ספציפי, הסבר על נושא, או שאלה כללית (דורש Vector Search).

        החזר רק מילה אחת: LIST או SEARCH.
        """

        decision = Settings.llm.complete(decision_prompt).text.strip().upper()
        print(f"🚦 Router Decision: {decision}")

        if "LIST" in decision:
            return StructuredDataEvent(query=query)

        # אם SEARCH - הולכים ל-Pinecone
        retriever = index.as_retriever(similarity_top_k=10)
        nodes = retriever.retrieve(query)
        return RetrievalEvent(query=query, nodes=nodes)

    @step
    async def handle_structured_data(self, ctx: Context, ev: StructuredDataEvent) -> SynthesisEvent:
        print("📊 Accessing structured_data.json...")
        try:
            with open("structured_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)

            # הפיכת ה-JSON לטקסט שה-LLM יכול לסכם
            context_str = json.dumps(data, indent=2, ensure_ascii=False)
            return SynthesisEvent(query=ev.query, nodes=[], structured_context=context_str)
        except FileNotFoundError:
            print("❌ Error: structured_data.json not found!")
            return SynthesisEvent(query=ev.query, nodes=[], structured_context="No structured data available.")

    @step
    async def postprocess_and_validate(self, ctx: Context, ev: RetrievalEvent) -> SynthesisEvent:
        print(f"🛠️ Reranking {len(ev.nodes)} nodes...")
        reranker = CohereRerank(api_key=os.getenv("COHERE_API_KEY"), top_n=3)
        refined_nodes = reranker.postprocess_nodes(ev.nodes, query_str=ev.query)

        if refined_nodes:
            score = refined_nodes[0].score
            print(f"📊 Cohere Top Score: {score}")
            # מנגנון חילוץ במידה והציון נמוך אך המידע קיים
            if score < 0.01:
                print("⚠️ Low confidence, but forcing through for synthesis.")
                return SynthesisEvent(query=ev.query, nodes=ev.nodes[:3])
            return SynthesisEvent(query=ev.query, nodes=refined_nodes)

        return SynthesisEvent(query=ev.query, nodes=[])

    @step
    async def synthesize(self, ctx: Context, ev: SynthesisEvent) -> StopEvent:
        print("✍️ Synthesizing final response...")

        if ev.structured_context:
            # פרומפט מיוחד לנתונים מובנים
            prompt = f"""
            בהתבסס על רשימת הנתונים המובנית הבאה:
            {ev.structured_context}

            ענה על השאלה: {ev.query}
            סדר את התשובה בצורה ברורה (בולטים/טבלה).
            """
        else:
            # פרומפט רגיל ל-RAG
            context = "\n".join([n.get_content() for n in ev.nodes])
            prompt = f"השתמש במידע הבא:\n{context}\n\nשאלה: {ev.query}\nתשובה:"

        response = Settings.llm.complete(prompt)
        return StopEvent(result=str(response))

async def run_ai_assistant(query: str, index: Any):
    workflow = RAGWorkflow(timeout=60, verbose=True)
    result = await workflow.run(query=query, index=index)
    return result