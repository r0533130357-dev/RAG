import os
import json
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, Settings
from llama_index.llms.openai import OpenAI
from llama_index.core.program import LLMTextCompletionProgram
from data_models import ExtractedData

load_dotenv()
Settings.llm = OpenAI(model="gpt-4o-mini")

PROMPT_TEMPLATE = """
עבור הטקסט הבא מתוך מסמכי הפרויקט, חלץ את כל ההחלטות, הכללים והאזהרות 
לפי המבנה המוגדר. חלץ רק מידע וודאי שמופיע בטקסט.
אם אין מידע רלוונטי לאחת הקטגוריות, החזר רשימה ריקה.

הטקסט:
{text}
"""


def run_extraction():
    # 1. קריאת כל הקבצים מתיקיית ה-data
    print("📂 Reading documents for extraction...")
    reader = SimpleDirectoryReader("./data", recursive=True)
    documents = reader.load_data()

    program = LLMTextCompletionProgram.from_defaults(
        output_cls=ExtractedData,
        prompt_template_str=PROMPT_TEMPLATE,
    )

    final_data = {"decisions": [], "rules": [], "warnings": []}

    # 2. מעבר על כל מסמך וחילוץ
    for doc in documents:
        print(f"🔍 Extracting from: {doc.metadata.get('file_name')}...")
        try:
            output = program(text=doc.get_content())

            # הוספת מקור הקובץ לכל החלטה
            for d in output.decisions:
                d.source_file = doc.metadata.get('file_name')
                final_data["decisions"].append(d.dict())

            final_data["rules"].extend([r.dict() for r in output.rules])
            final_data["warnings"].extend([w.dict() for w in output.warnings])
        except Exception as e:
            print(f"❌ Error in {doc.metadata.get('file_name')}: {e}")

    # 3. שמירה ל-JSON
    with open("structured_data.json", "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=4, ensure_ascii=False)

    print(
        f"✅ Extraction complete! Found {len(final_data['decisions'])} decisions, {len(final_data['rules'])} rules, and {len(final_data['warnings'])} warnings.")


if __name__ == "__main__":
    run_extraction()