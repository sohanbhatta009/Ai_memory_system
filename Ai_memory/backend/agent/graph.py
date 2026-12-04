from langgraph.graph import StateGraph, START, END
from .schemas import State
from .nodes import memory_retrival, agent, memory_decision_fact_extractor, extracted_memory_updater, add_and_update

graph = StateGraph(State)

graph.add_node("memory_retrival", memory_retrival)
graph.add_node("agent", agent)
graph.add_node("memory_decision_fact_extractor", memory_decision_fact_extractor)
graph.add_node("extracted_memory_updater", extracted_memory_updater)
graph.add_node("add_and_update", add_and_update)

def memory_router(state: State) -> str:

    should_save = state.should_save

    if should_save:
        return "extracted_memory_updater"
    else:
        return "end"



graph.add_edge(START, "memory_retrival")
graph.add_edge("memory_retrival", "agent")
graph.add_edge("agent", "memory_decision_fact_extractor")

graph.add_conditional_edges(
    "memory_decision_fact_extractor",
    memory_router,
    {
        "extracted_memory_updater": "extracted_memory_updater",
        "end" : END
    }
)

graph.add_edge("extracted_memory_updater", "add_and_update")
graph.add_edge("add_and_update", END)

compiled_graph = graph.compile()

