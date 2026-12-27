from streamlit import cache_resource
from src.embeddings import open_store
from langchain_core.messages import AIMessage
from src.agent import agent

@cache_resource(show_spinner=False)
def get_store():
    return open_store()

def retrieve_context(question):
    documents = get_store().max_marginal_relevance_search(
        question,
        k=5,
        fetch_k=15,
        lambda_mult=0.7,
    )

    if not documents:
        return "No relevant knowledge was found."

    context_parts = []

    for index,document in enumerate(documents, start=1):
        metadata = document.metadata
        section_id = metadata.get("section_id")

        context_parts.append(
            f"""
            SOURCE {index}
            Section ID: {section_id}
            Source file: {metadata.get("source_file")}

            CONTENT:
            {document.page_content}
            """
        )

    return "\n".join(context_parts)

def get_final_answer(result):
    for message in reversed(result["messages"]):
        if isinstance(message, AIMessage):
            if not message.tool_calls:
                return message.content
    return "I could not generate a response."

def respond(question, messages=(), *, context=None):
    if context is None:
        context = retrieve_context(question)

    user_message = f"""
        Customer question:
        {question}

        Relevant knowledge-base context:
        {context}

        Answer the customer using the context above.
        Use tools when required.
        """

    result = agent.invoke({
        "messages": [*messages, {"role": "user", "content": user_message}]
    })
    return {"answer": get_final_answer(result), "messages": result["messages"]}
