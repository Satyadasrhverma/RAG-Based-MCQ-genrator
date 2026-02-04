from dotenv import load_dotenv
load_dotenv()


from pypdf import PdfReader


from langchain_text_splitters import RecursiveCharacterTextSplitter


from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


def process_pdf_and_generate_mcqs(pdf_path: str):

    reader = PdfReader(pdf_path)
    full_text = ""

    for page in reader.pages:
        full_text += page.extract_text() or ""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,     # manageable context
        chunk_overlap=200    # continuity maintain
    )

    documents = splitter.create_documents([full_text])
    # ab documents = [chunk1, chunk2, chunk3, ...]


    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_db = FAISS.from_documents(documents, embeddings)
    # har chunk ka vector FAISS me store ho gaya


  
    retriever = vector_db.as_retriever(
        search_kwargs={"k": 5}   # top 5 important parts
    )

    important_docs = retriever.invoke(
        "core concepts, definitions, key ideas, exam important topics"
    )
  
    llm = HuggingFaceEndpoint(
        repo_id="meta-llama/Llama-3.1-8B-Instruct",
        task="text-generation"
    )

    model = ChatHuggingFace(llm=llm)


  
    prompt = PromptTemplate(
        input_variables=["text"],
        template="""
Create 2 exam-oriented MCQs using ONLY the content below.

Rules:
- Questions must be factual
- Answer must come from the content
- Explanation must justify the answer

Format:
Q. Question
A. option
B. option
C. option
D. option
Answer: X
Explanation: short explanation from content

Content:
{text}
"""
    )

    chain = prompt | model | StrOutputParser()


  
    mcqs = []

    for doc in important_docs:
        result = chain.invoke({"text": doc.page_content})
        mcqs.append(result)


    return "\n\n".join(mcqs)
