from app.Tools.web_search_tool import WebSearchTool


tool = WebSearchTool()


results = tool.run(
    "What are the latest developments in RAG?"
)


print("\nNumber of results:", len(results))


for index, result in enumerate(
    results,
    start=1
):

    print("\n==============================")
    print(f"Result {index}")
    print("==============================")

    print("Title:", result["title"])

    print("URL:", result["url"])

    print(
        "Content:",
        result["content"][:300]
    )