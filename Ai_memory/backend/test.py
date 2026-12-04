from agent.nodes import memory_retrival
from agent.schemas import State
from agent.llm_models import google_llm, openai_llm
from agent.graph import compiled_graph

print("\n\n")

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


res = compiled_graph.invoke(state)

print(f"\n\n{res}")

print(f"\n\n{res["final_result"]}")

print(f"\n\n{res["should_save"]}")

print(f"\n\n{res["extracted_facts"]}")

print(res.get("updated_extracted_facts", []))

print("\n\n")

# res = google_llm.invoke("Just say ok")

# print(res)