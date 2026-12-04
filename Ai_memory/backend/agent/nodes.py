from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate
from memory.embedding import embed_text
from memory.memory_rag import add_memory, recall
from .llm_models import openai_llm, decision_llm, extracted_facts_updater_llm
from .schemas import State
from langchain_core.messages import BaseMessage
from .prompts import AGENT_SYSTEM_PROMPT,MEMORY_DICISION_PROMPT, MEMORY_UPDATE_PROMPT

def memory_retrival(state: State) -> dict:
    query = state.query

    if not query:
        raise ValueError("Memory retricval do not have query!")

    try:
        res = recall(query=query)
    except Exception as e:
        raise ValueError(f"Something went wrong with memory retrival node : {e}")

    return {
        "retrieved_memories": res
    }

def _format_conversation(messages: list[BaseMessage]) -> str:
    if not messages:
        return "(no previous messages)"

    role_map = {
        "human": "User",
        "ai": "Assistant",
        "system": "System"
    }

    return "\n".join(
        f"{role_map.get(m.type, m.type)}: {m.content}"
        for m in messages
    )

def _format_memories(memories: list[dict]) -> str:
    if not memories:
        return "(no memories retrieved)"

    lines = [
        f"- {m['text']}"
        for m in memories
        if m.get("text")
    ]

    return "\n".join(lines) if lines else "(no memories retrieved)"


def agent(state: State) -> dict:

    query = state.query
    retrieved_memories = _format_memories(state.retrieved_memories)
    recent_messages = _format_conversation(state.messages[-6:])

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system", AGENT_SYSTEM_PROMPT

            ),
            (
                "human",
                """
                current query : {query}
                retrieved_memories : {retrieved_memories}
                recent_messages: {recent_messages}
                """

            )
        ]
    )


    chain = prompt | openai_llm

    try:
        res = chain.invoke(
            {
                "query": query,
                "retrieved_memories": retrieved_memories,
                "recent_messages": recent_messages
            }
        )

    except Exception as e:
        raise ValueError(f"Something went wrong in agent node! : {e}")

    return {
        "final_result": res.content,
        "messages": [res]
    }

def memory_decision_fact_extractor(state: State) -> dict:

    final_result = state.final_result
    query = state.query

    if not final_result or not query:
        raise ValueError(f"Final answer and query are needed inorder to determine whether to save or not!")

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", MEMORY_DICISION_PROMPT),
            (
                "human",
                """
                user's query : {query}
                final_result : {final_result}
                """
            )
        ]
    )

    chain = prompt | decision_llm

    try:
        res = chain.invoke(
            {
                "query": query,
                "final_result": final_result
            }
        )
    except Exception as e:
        raise ValueError(f"Something went wrong in memory decison: {e}")

    return {
        "should_save": res.should_save,
        "extracted_facts": res.extracted_facts
    }


def extracted_memory_updater(state: State) -> dict:

    extracted_facts = state.extracted_facts
    retrieved_memories = state.retrieved_memories

    if not extracted_facts:
        raise ValueError(f"no extracted_facts found!")

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", MEMORY_UPDATE_PROMPT),
            (
                "human",
                """
                extracted_facts: {extracted_facts}

                retrieved_memories: {retrieved_memories}
                """
            )
        ]
    )

    chain = prompt | extracted_facts_updater_llm

    try:
        res = chain.invoke(
            {
                "extracted_facts": extracted_facts,
                "retrieved_memories": retrieved_memories
            }
        )
    except Exception as e:
        raise ValueError(f"Something went wrong in extracted_memory_updater:{e}")


    return {
        "updated_extracted_facts": res.updates
    }


def add_and_update(state: State) -> dict:

    updated_extracted_facts = state.updated_extracted_facts

    if not updated_extracted_facts:
        raise ValueError("No updated_extracted_facts!!")

    updated_facts_list_dict = [item.model_dump() for item in updated_extracted_facts]

    for facts in updated_facts_list_dict:
        key = facts["key"]
        fact = facts["fact"]
        action = facts["action"]

        add_memory(
            key=key,
            text=fact
        )

        print(f"{action.upper()}: {key} -> {fact}")

    return {}

