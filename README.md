# 🤖 AI Engineer RAG Assistant

מערכת **RAG (Retrieval-Augmented Generation)** מתקדמת מבוססת **LlamaIndex Workflows**. המערכת נועדה לנתח תיעוד טכני של פרויקטים (קבצי Markdown) ולספק תשובות מדויקות תוך שימוש בניתוב חכם בין חיפוש סמנטי לשליפת נתונים מובנים.

## 🌟 תכונות מרכזיות (Key Features)

- **Intelligent Routing:** המערכת מנתחת את שאלת המשתמש ומחליטה אם לבצע חיפוש וקטורי ב-Pinecone (לשאלות תוכן) או שליפה מקובץ נתונים מובנה (לשאלות רשימתיות וסיכומי החלטות).
- **Hybrid Data Access:**
  - **Vector Store:** אינטגרציה עם **Pinecone** לאחסון ושליפה של Embeddings.
  - **Structured Data:** חילוץ אוטומטי של החלטות טכניות, כללי UI ואזהרות לקובץ JSON בעזרת GPT-4o.
- **Advanced Reranking:** שימוש ב-**Cohere Rerank** לדירוג מחדש של התוצאות והבטחת רלוונטיות מקסימלית.
- **Event-Driven Workflow:** ארכיטקטורה מבוססת אירועים המאפשרת ניהול לוגיקה מורכבת בצורה נקייה ויציבה.
- **Modern UI:** ממשק משתמש מעוצב ב-**Gradio** הכולל בועות צ'אט מעוצבות וחוויית משתמש חלקה.

## 📊 ארכיטקטורה ותרשים זרימה (Workflow)

המערכת פועלת לפי תרשים הזרימה הבא:

```mermaid
graph TD
    User([משתמש שואל שאלה]) --> Router{Router Step}
    
    Router -- "שאלה רשימתית (LIST)" --> JSON_Fetch[שליפה מ-structured_data.json]
    Router -- "שאלה כללית (SEARCH)" --> Vector_Search[חיפוש ב-Pinecone Vector DB]
    
    Vector_Search --> Rerank[Cohere Reranking]
    Rerank --> Validate{Validation Step}
    
    Validate -- "Low Score" --> Force[Manual Recovery Logic]
    Validate -- "High Score" --> Synthesize
    
    JSON_Fetch --> Synthesize[LLM Synthesis Step]
    Force --> Synthesize
    
    Synthesize --> Response([תשובה סופית למשתמש])
    
    style Router fill:#f96,stroke:#333,stroke-width:2px
    style JSON_Fetch fill:#bbf,stroke:#333
    style Vector_Search fill:#bbf,stroke:#333
```

## 🛠️ טכנולוגיות בשימוש

| תחום | טכנולוגיה |
| :--- | :--- |
| **LLM** | OpenAI GPT-4o / GPT-4o-mini |
| **Framework** | LlamaIndex (Workflows, PydanticProgram) |
| **Vector DB** | Pinecone |
| **Reranker** | Cohere API |
| **UI** | Gradio |
| **Data Extraction** | JSON & Pydantic |

---

## 🚀 הוראות הרצה

### 1. התקנת תלויות
ודאו שאתם בסביבה וירטואלית והריצו את הפקודה הבאה:
```bash
pip install -r requirements.txt
```
### 2. הגדרת משתני סביבה
צרו קובץ בשם `.env` בתיקייה הראשית של הפרויקט והוסיפו את המפתחות האישיים שלכם בפורמט הבא:

```env
OPENAI_API_KEY=your_key_here
PINECONE_API_KEY=your_key_here
COHERE_API_KEY=your_key_here
```
### 3. חילוץ נתונים מובנים (Data Extraction)
המערכת כוללת רכיב חילוץ המנתח את מסמכי המקור ומייצר בסיס נתונים מובנה בפורמט JSON. יש להריץ שלב זה לפני ההרצה הראשונה של הממשק, או בכל פעם שמתעדכנים קבצי המקור בתיקיית הנתונים:

```bash
python extractor.py
```
### 4. הרצת האפליקציה
לאחר סיום שלב החילוץ, ניתן להריץ את שרת ה-Gradio ולגשת לממשק הצ'אט:

```bash
python app.py
```
---

## ❓ דוגמאות לשאלות שה-Agent יודע לענות

המערכת תוכננה לזהות את סוג השאלה ולנתב אותה למסלול השליפה האופטימלי:

* **🔍 שאלת חיפוש סמנטי (RAG):**
    > *"מהם צבעי המותג העיקריים של המערכת?"*
    *(בשאלה זו המערכת תבצע חיפוש וקטורי ב-Pinecone ותחזיר תשובה מבוססת הקשר).*

* **📊 שאלת מידע מובנה (Structured Data):**
    > *"תן לי רשימה של כל ההחלטות הטכניות שהתקבלו בפרויקט."*
    *(בשאלה זו ה-Router יזהה צורך ברשימה וישלוף את הנתונים ישירות מתוך ה-JSON המובנה).*

* **⚠️ שאלת הנחיות ואזהרות:**
    > *"אילו אזהרות קיימות לגבי ה-Auth במערכת?"*
    *(שילוב של שליפה מובנית וסיכום של ה-LLM).*

---

### 🎓 סיכום פרויקט
הפרויקט מדגים יישום מקצה לקצה של סוכן בינה מלאכותית חכם, המשלב טכניקות מתקדמות של **Data Extraction**, **Hybrid Routing** ו-**Workflow Management** בעזרת הכלים החדשניים ביותר בשוק.

**פותח על ידי Michal Brecher - 2026** 🚀