from app.db.database import SessionLocal
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.services.document_service import DocumentService
from app.services.search_service import SearchService


db = SessionLocal()

document_service = DocumentService()
search_service = SearchService()


try:

    # =====================================================
    # STEP 1: Create document with OLD content
    # =====================================================

    document = document_service.create_document(
        db,
        DocumentCreate(
            title="RAG Update Test",
            category="Medical",
            description="Testing document update with RAG",
            content=(
                "The patient has diabetes. "
                "The patient has hypertension."
            )
        )
    )

    print("\n========================================")
    print("DOCUMENT CREATED")
    print("========================================")
    print("Document ID:", document.id)
    print("Content:", document.content)

    # =====================================================
    # STEP 2: Check FAISS after creation
    # =====================================================

    print("\n========================================")
    print("FAISS AFTER CREATION")
    print("========================================")

    print(
        "Vectors:",
        document_service.vector_service.vector_store.index.ntotal
    )

    print(
        "Chunk IDs:",
        document_service.vector_service.vector_store.chunk_ids
    )

    # =====================================================
    # STEP 3: Search OLD content
    # =====================================================

    result = search_service.search(
        db,
        "What disease does the patient have?",
        top_k=3
    )

    print("\n========================================")
    print("SEARCH BEFORE UPDATE")
    print("========================================")

    print("Answer:")
    print(result["answer"])

    print("Sources:")
    print(result["sources"])

    # =====================================================
    # STEP 4: Update document content
    # =====================================================

    updated_document = document_service.update_document(
        db,
        document.id,
        DocumentUpdate(
            content=(
                "The patient has asthma. "
                "The patient has high cholesterol."
            )
        )
    )

    print("\n========================================")
    print("DOCUMENT UPDATED")
    print("========================================")

    print("Document ID:", updated_document.id)
    print("New Content:", updated_document.content)

    # =====================================================
    # STEP 5: Check chunks after update
    # =====================================================

    chunks = (
        document_service.chunk_repository
        .get_by_document_id(
            db,
            document.id
        )
    )

    print("\n========================================")
    print("NEW CHUNKS")
    print("========================================")

    for chunk in chunks:

        print({
            "id": chunk.id,
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "content": chunk.content
        })

    # =====================================================
    # STEP 6: Check FAISS after update
    # =====================================================

    print("\n========================================")
    print("FAISS AFTER UPDATE")
    print("========================================")

    print(
        "Vectors:",
        document_service.vector_service.vector_store.index.ntotal
    )

    print(
        "Chunk IDs:",
        document_service.vector_service.vector_store.chunk_ids
    )

    # =====================================================
    # STEP 7: Search NEW content
    # =====================================================

    result = search_service.search(
        db,
        "What disease does the patient have?",
        top_k=3
    )

    print("\n========================================")
    print("SEARCH AFTER UPDATE")
    print("========================================")

    print("Answer:")
    print(result["answer"])

    print("Sources:")
    print(result["sources"])

finally:

    db.close()