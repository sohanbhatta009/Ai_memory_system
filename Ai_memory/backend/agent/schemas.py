from pydantic import BaseModel, Field
from typing import List, Annotated, Optional, Literal
from langgraph.graph import add_messages

class State(BaseModel):

    messages: Annotated[List, add_messages]

    query: str

    search_result: Optional[str] = None

    retrieved_memories: Optional[List[dict]] = None

    final_result: Optional[str] = None

    should_save: bool = False

    extracted_facts: Optional[List] = None

    updated_extracted_facts: Optional[List] = None


class MemoryDecision(BaseModel):
    should_save: bool
    extracted_facts: list[str]

class MemoryFact(BaseModel):
    action: Literal["add", "update"]
    key: str
    fact: str

class MemoryUpdates(BaseModel):
    updates: List[MemoryFact]
