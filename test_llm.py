from app.services.llm_service import LLMService


llm_service = LLMService()


context = """
Document: diabetes

Patient Clinical Report.

Patient has Type 2 diabetes.

The patient also has hypertension.

Blood pressure is 150/95.

Blood glucose level is elevated.
"""

query = "Which document talks about diabetes?"


answer = llm_service.generate_answer(
    query=query,
    context=context
)


print("Answer:")
print(answer)