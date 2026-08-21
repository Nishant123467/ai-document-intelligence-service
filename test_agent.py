from app.services.agent_service import AgentService
from app.db.database import SessionLocal


db = SessionLocal()

try:

    agent = AgentService()

    result = agent.run(
    db=db,
    question="""
What does my uploaded document say about diabetes,
and what are the latest developments in diabetes treatment?
"""
)

    print("\n==============================")
    print("FINAL ANSWER")
    print("==============================")

    print(result["answer"])


    print("\n==============================")
    print("TOOLS USED")
    print("==============================")

    print(result["tools_used"])


    print("\n==============================")
    print("EXECUTION STEPS")
    print("==============================")

    for step in result["steps"]:
        print(step)


    print("\n==============================")
    print("SOURCES")
    print("==============================")

    for source in result["sources"]:
        print(source)


finally:

    db.close()