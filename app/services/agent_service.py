import json
import logging
import os
import time

from sqlalchemy.orm import Session

from openai import (
    OpenAI,
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError,
)

from app.core.exceptions import AIServiceException

from app.Tools.web_search_tool import WebSearchTool
from app.Tools.document_search_tool import DocumentSearchTool


logger = logging.getLogger(__name__)


class AgentService:

    def __init__(self):

        # =====================================================
        # OPENAI CLIENT
        # =====================================================

        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise AIServiceException(
                "OPENAI_API_KEY is not configured"
            )

        self.client = OpenAI(
            api_key=api_key,
            timeout=30.0
        )

        self.model = "gpt-5-mini"

        # =====================================================
        # TOOLS
        # =====================================================

        self.web_search_tool = WebSearchTool()

        self.document_search_tool = (
            DocumentSearchTool()
        )

        # =====================================================
        # AGENT CONFIGURATION
        # =====================================================

        # We only need a small number of tool rounds.
        #
        # The normal flow should be:
        #
        # Round 1:
        # Agent decides which tools are required.
        #
        # After tools are executed:
        # We make a final LLM call.
        #
        self.max_tool_rounds = 2

        logger.info(
            "AgentService initialized"
        )

    # =========================================================
    # TOOL DEFINITIONS
    # =========================================================

    def _get_tools(self):

        return [

            # =================================================
            # DOCUMENT SEARCH
            # =================================================

            {
                "type": "function",

                "name": "document_search",

                "description": (
                    "Search the user's uploaded documents. "
                    "Use this tool when the question refers to "
                    "uploaded documents, private files, reports, "
                    "medical reports, lab reports, or information "
                    "contained inside the user's documents."
                ),

                "parameters": {

                    "type": "object",

                    "properties": {

                        "question": {
                            "type": "string",
                            "description": (
                                "The question to search within "
                                "the user's uploaded documents."
                            )
                        }

                    },

                    "required": [
                        "question"
                    ],

                    "additionalProperties": False
                }
            },

            # =================================================
            # WEB SEARCH
            # =================================================

            {
                "type": "function",

                "name": "web_search",

                "description": (
                    "Search the public web for current, recent, "
                    "latest, external, or publicly available "
                    "information. Use this when the user asks "
                    "for latest developments, recent news, "
                    "current research, or information that may "
                    "have changed recently."
                ),

                "parameters": {

                    "type": "object",

                    "properties": {

                        "query": {
                            "type": "string",
                            "description": (
                                "The search query to send to "
                                "the public web."
                            )
                        }

                    },

                    "required": [
                        "query"
                    ],

                    "additionalProperties": False
                }
            }
        ]

    # =========================================================
    # SYSTEM INSTRUCTIONS
    # =========================================================

    def _get_instructions(self):

        return """
You are an AI Document Intelligence Agent.

You have access to TWO tools:

1. document_search
2. web_search

Your job is to determine which tools are necessary to answer
the user's question accurately.

==================================================
DOCUMENT_SEARCH
==================================================

Use document_search when the user asks about:

- uploaded documents
- uploaded files
- uploaded reports
- medical reports
- lab reports
- patient information contained in uploaded files
- private document information
- information inside PDFs or files
- "my document"
- "my uploaded report"
- "according to the uploaded document"

Examples:

"What is the patient's blood pressure?"

→ document_search

"What does my uploaded document say about diabetes?"

→ document_search

"Which uploaded document contains information about HbA1c?"

→ document_search


==================================================
WEB_SEARCH
==================================================

Use web_search when the user asks about:

- latest information
- current information
- recent information
- today's information
- current research
- recent research
- recent developments
- current technology
- current news
- public information
- information that may have changed recently

Examples:

"What are the latest developments in RAG?"

→ web_search

"What is the latest research on diabetes?"

→ web_search

"What happened recently in AI?"

→ web_search


==================================================
BOTH TOOLS
==================================================

If the question requires BOTH private document information
AND current/public information, use BOTH tools.

Example:

"What does my uploaded document say about diabetes and
what are the latest developments in diabetes treatment?"

Required:

1. document_search
2. web_search

Do NOT replace document evidence with web information.

Do NOT replace current web information with old uploaded
documents.


==================================================
IMPORTANT TOOL RULE
==================================================

Use each required tool only when necessary.

Do not repeatedly call the same tool for the same question.

Do not repeatedly search the web for slightly different
queries unless additional information is genuinely required.

Once the required tool results have been received, use those
results to construct the final answer.


==================================================
FINAL ANSWER
==================================================

After the required tools have been executed, generate a
clear final answer.

Clearly distinguish between:

Document evidence

and

Web evidence.

For example:

Document evidence:
According to the uploaded document...

Latest web information:
Recent public information indicates...

Do not invent information.

Do not expose private chain-of-thought.

You may provide a short execution summary showing which
tools were used.
"""

    # =========================================================
    # EXECUTE DOCUMENT SEARCH
    # =========================================================

    def _execute_document_search(
        self,
        db: Session,
        question: str
    ):

        logger.info(
            "Executing document_search | question=%s",
            question
        )

        result = self.document_search_tool.run(
            db=db,
            question=question,
            top_k=5
        )

        return result

    # =========================================================
    # EXECUTE WEB SEARCH
    # =========================================================

    def _execute_web_search(
        self,
        query: str
    ):

        logger.info(
            "Executing web_search | query=%s",
            query
        )

        results = self.web_search_tool.run(
            query=query
        )

        return {
            "results": results
        }

    # =========================================================
    # EXECUTE TOOL
    # =========================================================

    def _execute_tool(
        self,
        db: Session,
        tool_name: str,
        arguments: dict
    ):

        logger.info(
            "Tool execution started | "
            "tool=%s | arguments=%s",
            tool_name,
            arguments
        )

        # =====================================================
        # DOCUMENT SEARCH
        # =====================================================

        if tool_name == "document_search":

            question = arguments.get(
                "question"
            )

            if not question:

                return {
                    "error": (
                        "document_search requires "
                        "'question'"
                    )
                }

            return self._execute_document_search(
                db=db,
                question=question
            )

        # =====================================================
        # WEB SEARCH
        # =====================================================

        if tool_name == "web_search":

            query = arguments.get(
                "query"
            )

            if not query:

                return {
                    "error": (
                        "web_search requires "
                        "'query'"
                    )
                }

            return self._execute_web_search(
                query=query
            )

        # =====================================================
        # UNKNOWN TOOL
        # =====================================================

        logger.error(
            "Unknown tool requested | tool=%s",
            tool_name
        )

        return {
            "error": (
                f"Unknown tool: {tool_name}"
            )
        }

    # =========================================================
    # BUILD FINAL ANSWER
    # =========================================================

    def _generate_final_answer(
        self,
        question: str,
        tool_results: list
    ) -> str:

        logger.info(
            "Generating final agent answer | "
            "tool_results=%s",
            len(tool_results)
        )

        # -----------------------------------------------------
        # Build evidence for final LLM
        # -----------------------------------------------------

        evidence_parts = []

        for index, item in enumerate(
            tool_results,
            start=1
        ):

            tool_name = item.get(
                "tool",
                "unknown"
            )

            result = item.get(
                "result",
                {}
            )

            evidence_parts.append(
                f"""
==================================================
TOOL RESULT {index}
==================================================

Tool:
{tool_name}

Result:
{json.dumps(result, indent=2, default=str)}
"""
            )

        evidence = "\n".join(
            evidence_parts
        )

        # -----------------------------------------------------
        # Final prompt
        # -----------------------------------------------------

        final_prompt = f"""
You are the final answer generator for an AI Document
Intelligence Agent.

The original user question is:

{question}

The following information was retrieved by the tools:

{evidence}

==================================================
YOUR TASK
==================================================

Answer the user's original question using the retrieved
evidence.

Rules:

1. Do not invent information.

2. Use uploaded document evidence when available.

3. Use web evidence when available.

4. If both document and web evidence are available, clearly
   distinguish them.

5. Do not mention internal tool execution details unless
   useful to the user.

6. Do not expose chain-of-thought.

7. Give a concise but useful answer.

8. If the retrieved evidence does not contain enough
   information, clearly say so.

9. For document evidence, use wording such as:
   "According to the uploaded document..."

10. For current web information, use wording such as:
   "Recent public information indicates..."

Now provide the final answer.
"""

        try:

            response = self.client.responses.create(

                model=self.model,

                instructions=(
                    "Generate only the final answer to "
                    "the user's question using the provided "
                    "tool evidence."
                ),

                input=[
                    {
                        "role": "user",
                        "content": final_prompt
                    }
                ],

                # IMPORTANT:
                #
                # No tools are provided here.
                #
                # Therefore the final LLM cannot start another
                # web_search/document_search loop.
                #
                tools=[]
            )

        except (
            APITimeoutError,
            APIConnectionError,
            RateLimitError,
            InternalServerError
        ) as error:

            logger.exception(
                "Final answer generation failed | error=%s",
                error
            )

            raise AIServiceException(
                "AI final answer service is temporarily unavailable"
            ) from error

        except Exception as error:

            logger.exception(
                "Unexpected final answer error | error=%s",
                error
            )

            raise AIServiceException(
                "AI final answer generation failed"
            ) from error

        answer = (
            response.output_text.strip()
            if response.output_text
            else ""
        )

        if not answer:

            answer = (
                "The AI agent could not generate "
                "a final answer."
            )

        return answer

    # =========================================================
    # RUN AGENT
    # =========================================================

    def run(
        self,
        db: Session,
        question: str
    ) -> dict:

        start_time = time.perf_counter()

        # =====================================================
        # VALIDATE QUESTION
        # =====================================================

        if not question or not question.strip():

            return {
                "question": question,
                "answer": (
                    "Question cannot be empty."
                ),
                "tools_used": [],
                "steps": [],
                "sources": []
            }

        question = question.strip()

        logger.info(
            "Agent started | question=%s",
            question
        )

        # =====================================================
        # INITIAL MODEL INPUT
        # =====================================================

        input_items = [
            {
                "role": "user",
                "content": question
            }
        ]

        # =====================================================
        # EXECUTION TRACKING
        # =====================================================

        tools_used = []

        steps = []

        all_sources = []

        tool_results = []

        # Keep track of executed queries so the agent cannot
        # repeatedly execute exactly the same search.
        executed_web_queries = set()

        executed_document_queries = set()

        # =====================================================
        # TOOL SELECTION / EXECUTION
        # =====================================================

        for round_number in range(
            1,
            self.max_tool_rounds + 1
        ):

            logger.info(
                "Agent tool-selection round started | "
                "round=%s",
                round_number
            )

            try:

                response = self.client.responses.create(

                    model=self.model,

                    instructions=self._get_instructions(),

                    input=input_items,

                    tools=self._get_tools(),

                    parallel_tool_calls=True
                )

            except (
                APITimeoutError,
                APIConnectionError,
                RateLimitError,
                InternalServerError
            ) as error:

                logger.exception(
                    "OpenAI agent request failed | "
                    "round=%s | error=%s",
                    round_number,
                    error
                )

                raise AIServiceException(
                    "AI agent service is temporarily unavailable"
                ) from error

            except Exception as error:

                logger.exception(
                    "Unexpected agent error | error=%s",
                    error
                )

                raise AIServiceException(
                    "AI agent encountered an unexpected error"
                ) from error

            # =================================================
            # FIND TOOL CALLS
            # =================================================

            tool_calls = [
                item
                for item in response.output
                if item.type == "function_call"
            ]

            # =================================================
            # NO TOOL CALL
            # =================================================
            #
            # If the model directly answers without using tools,
            # return that answer.
            #
            # =================================================

            if not tool_calls:

                answer = (
                    response.output_text.strip()
                    if response.output_text
                    else ""
                )

                if not answer:

                    answer = (
                        "The AI agent did not generate "
                        "an answer."
                    )
                
                steps.append({
        "step": len(steps) + 1,
        "action": "synthesize",
        "purpose": (
            "Combine the evidence retrieved from the "
            "executed tools and generate the final answer."
        ),
        "tools_combined": tools_used
    })

                total_duration = (
                    time.perf_counter()
                    - start_time
                )

                logger.info(
                    "Agent completed without tools | "
                    "duration=%.4fs",
                    total_duration
                )

                return {

                    "question": question,

                    "answer": answer,

                    "tools_used": tools_used,

                    "steps": steps,

                    "sources": all_sources,

                    "processing_time": round(
                        total_duration,
                        4
                    )
                }

            # =================================================
            # STORE MODEL OUTPUT
            # =================================================

            input_items.extend(
                response.output
            )

            # =================================================
            # EXECUTE TOOL CALLS
            # =================================================

            for tool_call in tool_calls:

                tool_name = tool_call.name

                # -------------------------------------------------
                # Parse arguments
                # -------------------------------------------------

                try:

                    arguments = json.loads(
                        tool_call.arguments
                    )

                except json.JSONDecodeError:

                    logger.error(
                        "Invalid tool arguments | "
                        "tool=%s | arguments=%s",
                        tool_name,
                        tool_call.arguments
                    )

                    arguments = {}

                    tool_result = {
                        "error": (
                            "Invalid tool arguments"
                        )
                    }

                else:

                    # =============================================
                    # PREVENT DUPLICATE DOCUMENT SEARCH
                    # =============================================

                    if tool_name == "document_search":

                        document_question = (
                            arguments.get(
                                "question",
                                ""
                            )
                            .strip()
                        )

                        if (
                            document_question
                            in executed_document_queries
                        ):

                            logger.warning(
                                "Skipping duplicate "
                                "document_search | question=%s",
                                document_question
                            )

                            tool_result = {
                                "documents": [],
                                "sources": [],
                                "message": (
                                    "This document search was "
                                    "already executed. Use the "
                                    "previous document evidence."
                                )
                            }

                        else:

                            executed_document_queries.add(
                                document_question
                            )

                            tool_result = (
                                self._execute_tool(
                                    db=db,
                                    tool_name=tool_name,
                                    arguments=arguments
                                )
                            )

                    # =============================================
                    # PREVENT DUPLICATE WEB SEARCH
                    # =============================================

                    elif tool_name == "web_search":

                        web_query = (
                            arguments.get(
                                "query",
                                ""
                            )
                            .strip()
                        )

                        if (
                            web_query
                            in executed_web_queries
                        ):

                            logger.warning(
                                "Skipping duplicate "
                                "web_search | query=%s",
                                web_query
                            )

                            tool_result = {
                                "results": [],
                                "message": (
                                    "This web search query was "
                                    "already executed. Use the "
                                    "previous web results."
                                )
                            }

                        else:

                            executed_web_queries.add(
                                web_query
                            )

                            tool_result = (
                                self._execute_tool(
                                    db=db,
                                    tool_name=tool_name,
                                    arguments=arguments
                                )
                            )

                    # =============================================
                    # UNKNOWN TOOL
                    # =============================================

                    else:

                        tool_result = (
                            self._execute_tool(
                                db=db,
                                tool_name=tool_name,
                                arguments=arguments
                            )
                        )

                # =================================================
                # TRACK TOOL
                # =================================================

                if tool_name not in tools_used:

                    tools_used.append(
                        tool_name
                    )

                # =================================================
                # TRACK EXECUTION STEP
                # =================================================

                steps.append({

                    "step": len(steps) + 1,

                    "tool": tool_name,

                    "arguments": arguments

                })

                # =================================================
                # STORE TOOL RESULT
                # =================================================

                tool_results.append({

                    "tool": tool_name,

                    "arguments": arguments,

                    "result": tool_result

                })

                # =================================================
                # COLLECT DOCUMENT SOURCES
                # =================================================

                if tool_name == "document_search":

                    if isinstance(
                        tool_result,
                        dict
                    ):

                        document_sources = (
                            tool_result.get(
                                "sources",
                                []
                            )
                        )

                        if document_sources:

                            all_sources.extend(
                                document_sources
                            )

                # =================================================
                # COLLECT WEB SOURCES
                # =================================================

                elif tool_name == "web_search":

                    if isinstance(
                        tool_result,
                        dict
                    ):

                        web_results = (
                            tool_result.get(
                                "results",
                                []
                            )
                        )

                        for result in web_results:

                            if not isinstance(
                                result,
                                dict
                            ):
                                continue

                            all_sources.append({

                                "type": "web",

                                "title": result.get(
                                    "title",
                                    ""
                                ),

                                "url": result.get(
                                    "url",
                                    ""
                                )

                            })

                # =================================================
                # SEND TOOL RESULT TO MODEL
                # =================================================

                input_items.append({

                    "type": "function_call_output",

                    "call_id": tool_call.call_id,

                    "output": json.dumps(
                        tool_result,
                        default=str
                    )

                })

            logger.info(
                "Tool execution completed | "
                "round=%s | tools=%s",
                round_number,
                [
                    call.name
                    for call in tool_calls
                ]
            )

            # =================================================
            # IMPORTANT
            # =================================================
            #
            # We now have the tool results.
            #
            # Instead of allowing the model to keep calling
            # tools forever, break out and make ONE final
            # answer-generation call without tools.
            #
            # =================================================

            break

        # =====================================================
        # GENERATE FINAL ANSWER
        # =====================================================

        try:

            answer = self._generate_final_answer(
                question=question,
                tool_results=tool_results
            )

        except AIServiceException:

            raise

        except Exception as error:

            logger.exception(
                "Final answer generation failed | error=%s",
                error
            )

            answer = (
                "The AI answer generation service is "
                "temporarily unavailable."
            )

        # =====================================================
        # TOTAL PROCESSING TIME
        # =====================================================

        total_duration = (
            time.perf_counter()
            - start_time
        )

        logger.info(
            "Agent completed | "
            "tools=%s | sources=%s | duration=%.4fs",
            tools_used,
            len(all_sources),
            total_duration
        )

        # =====================================================
        # FINAL RESPONSE
        # =====================================================

        return {

            "question": question,

            "answer": answer,

            "tools_used": tools_used,

            "steps": steps,

            "sources": all_sources,

            "processing_time": round(
                total_duration,
                4
            )
        }