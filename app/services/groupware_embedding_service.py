import requests
from datetime import datetime
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_classic.embeddings import CacheBackedEmbeddings
from langchain_classic.storage import LocalFileStore
from pathlib import Path
import hashlib

# 그룹웨어 API 설정
GROUPWARE_API_BASE_URL = "http://test.daouoffice.com/openapi/docs" # HTTP로 가정, HTTPS인 경우 조정
CHROMA_PERSIST_DIRECTORY = "./chroma"
CHROMA_COLLECTION_NAME = "groupware-docs"
CACHE_DIRECTORY = "./cache/"

def _generate_document_id(data: Dict[str, Any]) -> str:
    """문서 내용에 기반하여 일관된 ID를 생성합니다."""
    # 고유하고 일관된 ID를 생성하기 위해 여러 필드의 조합을 해시합니다.
    unique_string = f"{data.get('title')}-{data.get('created_at')}-{data.get('version')}-{data.get('created_by')}"
    return hashlib.sha256(unique_string.encode('utf-8')).hexdigest()

def fetch_groupware_documents(folder_id: str) -> List[Dict[str, Any]]:
    """주어진 폴더 ID에 대해 그룹웨어 API에서 문서를 가져옵니다."""
    url = f"{GROUPWARE_API_BASE_URL}/{folder_id}"
    try:
        response = requests.get(url)
        response.raise_for_status() # HTTP 오류 발생 시 예외를 발생시킵니다.
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"그룹웨어 API에서 문서를 가져오는 중 오류 발생: {e}")
        return []

def transform_to_langchain_documents(raw_documents: List[Dict[str, Any]]) -> List[Document]:
    """원시 그룹웨어 문서 데이터를 LangChain Document 객체로 변환합니다."""
    langchain_documents = []
    for doc_data in raw_documents:
        # API가 'title', 'created_at', 'version', 'created_by'를 반환한다고 가정합니다.
        # 실제 API 응답에서 다른 이름을 사용하는 경우 이 키를 조정하십시오.
        title = doc_data.get('title', '제목 없음')
        created_at = doc_data.get('created_at', '')
        version = doc_data.get('version', '')
        created_by = doc_data.get('created_by', '알 수 없음')
        
        # ChromaDB에서 'id'가 고유한지 확인합니다.
        doc_id = _generate_document_id(doc_data)

        # page_content는 임베딩될 주요 텍스트입니다.
        page_content = title # 또는 f"{title}\n{description}"와 같이 여러 필드의 조합 (설명 필드가 있는 경우)

        # 추가 정보를 저장하기 위한 메타데이터
        metadata = {
            "created_at": created_at,
            "version": version,
            "created_by": created_by,
            "source": f"groupware_folder_{folder_id}", # 구분을 위한 출처 추가
            "title": title # 메타데이터에도 제목 유지
        }
        
        langchain_documents.append(
            Document(page_content=page_content, metadata=metadata)
        )
    return langchain_documents

def embed_and_store_documents(documents: List[Document], folder_id: str):
    """LangChain 문서를 임베딩하고 ChromaDB에 저장합니다."""
    if not documents:
        print("임베딩하고 저장할 문서가 없습니다.")
        return

    print(f"폴더 ID: {folder_id}에 대해 {len(documents)}개의 문서를 임베딩하고 저장합니다.")

    base_embedding = OpenAIEmbeddings(model="text-embedding-3-small")
    store = LocalFileStore(CACHE_DIRECTORY)
    cached_embedding = CacheBackedEmbeddings.from_bytes_store(
        base_embedding,
        store,
        namespace=base_embedding.model
    )

    # 특정 컬렉션으로 ChromaDB를 초기화합니다.
    # 컬렉션이 존재하면 로드하고, 그렇지 않으면 생성합니다.
    database = Chroma(
        persist_directory=CHROMA_PERSIST_DIRECTORY,
        embedding_function=cached_embedding,
        collection_name=CHROMA_COLLECTION_NAME
    )

    # 문서 추가. Document 객체에 ID가 제공되지 않은 경우 Chroma.add_documents는 자동으로 ID를 처리합니다.
    # 그러나 재실행으로 인한 중복을 방지하고 일관성을 보장하려면 ID를 관리하는 것이 좋습니다.
    # 현재는 Chroma가 내부 ID를 처리하도록 합니다. 명시적인 외부 ID가 필요한 경우에만 ID를 관리합니다.

    # ID별로 upsert해야 하는 경우:
    # ids = [_generate_document_id(doc.metadata) for doc in documents]
    # database.add_documents(documents=documents, ids=ids)

    # add_documents를 사용하면 Document 객체에 ID가 제공되지 않은 경우 Chroma가 UUID를 생성합니다.
    # _generate_document_id에서 ID를 생성하므로, 이 ID를 전달해야 합니다.
    # Langchain Document 객체는 Chroma 사용을 위한 'id' 매개변수를 직접 생성자에서 받지 않습니다.
    # Chroma의 add_documents는 'ids' 목록을 받습니다.
    
    # ChromaDB의 add_documents 메서드를 위한 ID 준비
    document_ids = [_generate_document_id(doc.metadata) for doc in documents]
    
    database.add_documents(documents=documents, ids=document_ids)
    
    print(f"ChromaDB 컬렉션 '{CHROMA_COLLECTION_NAME}'에 {len(documents)}개의 문서가 성공적으로 임베딩 및 저장되었습니다.")

def run_groupware_embedding_process(folder_id: str):
    """
    그룹웨어 문서를 가져오고, 변환하고, 임베딩하고, 저장하는 과정을 총괄하는 주요 함수입니다.
    """
    print(f"폴더 ID: {folder_id}에 대한 그룹웨어 문서 임베딩 프로세스를 시작합니다...")
    raw_docs = fetch_groupware_documents(folder_id)
    if raw_docs:
        langchain_docs = transform_to_langchain_documents(raw_docs)
        embed_and_store_documents(langchain_docs, folder_id)
    else:
        print("처리할 원시 문서가 없습니다.")
    print("그룹웨어 문서 임베딩 프로세스가 완료되었습니다.")

if __name__ == "__main__":
    # 예시 사용법: 실제 폴더 ID로 교체하십시오.
    # 실제 시나리오에서는 이 folder_id가 구성 파일이나 폴더 목록에서 올 수 있습니다.
    EXAMPLE_FOLDER_ID = "12345" 
    run_groupware_embedding_process(EXAMPLE_FOLDER_ID)
