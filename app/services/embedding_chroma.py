from langchain_community.document_loaders import Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pathlib import Path
from langchain_chroma import Chroma
from langchain_classic.embeddings import CacheBackedEmbeddings
from langchain_classic.storage import LocalFileStore

def get_embedding():
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=200
    )

    #파일읽어 쪼개기
    # todo DO 문서관리 api 호출하여 데이터 저장하기
    # todo 스케쥴러로 구현
    BASE_DIR = Path(__file__).resolve().parent.parent
    doc_path = BASE_DIR / 'tax.docx'
    loader = Docx2txtLoader(doc_path)
    document_list = loader.load_and_split(text_splitter=text_splitter)

    #캐시선언
    base_embedding = OpenAIEmbeddings(model="text-embedding-3-small")

    store = LocalFileStore("./cache/")
    cached_embedding = CacheBackedEmbeddings.from_bytes_store(
        base_embedding,
        store,
        namespace = base_embedding.model
    )

    #쪼갠 파일을 임베딩하여 chroma + 캐시에 저장
    database = Chroma.from_documents(
        documents=document_list,
        embedding=cached_embedding,
        collection_name='chroma-tax',
        persist_directory="./chroma"
    )

    return "ok"