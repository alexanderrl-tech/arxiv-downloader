from retrieval import load_vector_db, format_docs
from config import OLLAMA_MODEL, LLM_TEMPERATURE, RETRIEVAL_K
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
import re
import os

llm = ChatOllama(
    # reasoning=True,
    model=OLLAMA_MODEL, 
    temperature=LLM_TEMPERATURE, 
)

def bot_reply(query):
    result = rag_chain.invoke(query)
    
    reasoning_match = re.search(r"<think>(.*?)</think>", result["answer"], re.DOTALL)
    reasoning = reasoning_match.group(1).strip() if reasoning_match else None
    answer = re.sub(r"<think>.*?</think>", "", result["answer"], flags=re.DOTALL).strip()
    source = result["source_docs"]

    sources = []
    sources = sorted({
    f"{os.path.basename(d.metadata['source'])} (Pg {d.metadata['page'] + 1})"
    for d in source
    })
    return reasoning, answer, sources

def bot_summary():
    docs = load_vector_db().get(limit=15)['documents']
    combined_context = "\n".join(docs)
    
    # 2. Ask the LLM to find the "Big Picture"
    analysis_prompt = f"""
    Analyze the following snippets from a research library:
    {combined_context}
    
    Identify:
    1. The 3 most common research themes.
    2. Any conflicting viewpoints between the papers.
    3. Suggestions for future research based on these gaps.
    """
    summary = llm.invoke(analysis_prompt)
    return summary

template = """
You are a Research Assistant. 
1. Use the provided context to answer the question. 
2. In your <think> section, identify which specific paper the information comes from.
3. If the answer is not in the context, state that you are using your general knowledge, but prioritize the documents.

Context: {context}

Question: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

rag_chain = (
    {
        "source_docs": load_vector_db().as_retriever(search_kwargs={"k": RETRIEVAL_K}), 
        "question": RunnablePassthrough()}
    | RunnablePassthrough.assign(context=lambda x: format_docs(x["source_docs"]))
    | RunnablePassthrough.assign(answer=prompt | llm | StrOutputParser())
)
