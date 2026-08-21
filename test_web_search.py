from app.services.web_search_service import WebSearchService


service = WebSearchService()


results = service.search(
    "What is Retrieval Augmented Generation?",
    max_results=5
)


print("\nNumber of results:", len(results))


for index, result in enumerate(
    results,
    start=1
):

    print("\n==============================")
    print(f"Result {index}")
    print("==============================")

    print("Title:")
    print(result["title"])

    print("\nURL:")
    print(result["url"])

    print("\nContent:")
    print(result["content"][:500])