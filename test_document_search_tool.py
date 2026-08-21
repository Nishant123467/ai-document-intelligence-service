from app.Tools.document_search_tool import DocumentSearchTool

from app.db.database import SessionLocal


db = SessionLocal()


try:

    tool = DocumentSearchTool()

    result = tool.run(
        db=db,
        question="What information is available in the uploaded documents?",
        top_k=5
    )

    print("\n==============================")
    print("ANSWER")
    print("==============================")

    print(result["answer"])


    print("\n==============================")
    print("SOURCES")
    print("==============================")

    for source in result["sources"]:

        print(
            f"\nDocument: "
            f"{source['document_title']}"
        )

        print(
            f"Score: "
            f"{source['score']}"
        )

        print(
            f"Reason: "
            f"{source['reason']}"
        )


finally:

    db.close()