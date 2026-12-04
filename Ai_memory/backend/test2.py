from agent.nodes import memory_retrival
from agent.schemas import State
from agent.llm_models import google_llm, openai_llm
from agent.graph import compiled_graph



query = input("Enter your query: ")

state = State(
    messages=[],
    query=query,
    search_result = "",
    retrieved_memories=[],
    context="",
    final_result="",
    should_save=False,
    extracted_facts = []
)
