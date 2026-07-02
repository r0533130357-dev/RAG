from pydantic import BaseModel, Field
from typing import List

class Decision(BaseModel):
    title: str = Field(description="כותרת ההחלטה הטכנית (למשל: בחירת מסד נתונים)")
    summary: str = Field(description="תמצית ההחלטה והנימוקים לה")
    source_file: str = Field(description="שם הקובץ ממנו נלקח המידע")

class Rule(BaseModel):
    rule: str = Field(description="תיאור הכלל או ההנחיה (למשל: חובה להשתמש ב-RTL)")
    scope: str = Field(description="היקף היישום של הכלל (UI, Backend, Security וכדומה)")

class WarningItem(BaseModel):
    area: str = Field(description="התחום הטכני אליו מתייחסת האזהרה")
    message: str = Field(description="תוכן האזהרה או הסיכון")

class ExtractedData(BaseModel):
    decisions: List[Decision]
    rules: List[Rule]
    warnings: List[WarningItem]