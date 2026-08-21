import logging

from ddgs import DDGS

from app.core.exceptions import AIServiceException


logger = logging.getLogger(__name__)


class WebSearchService:

    def __init__(self):

        self.client = DDGS(
            timeout=20
        )

        logger.info(
            "WebSearchService initialized"
        )


    def search(
        self,
        query: str,
        max_results: int = 5
    ) -> list:

        # ==============================================
        # 1. Validate query
        # ==============================================

        if not query or not query.strip():

            raise AIServiceException(
                "Web search query cannot be empty"
            )

        query = query.strip()

        logger.info(
            "Web search started | query=%s",
            query
        )


        # ==============================================
        # 2. Execute search
        # ==============================================

        try:

            search_results = self.client.text(
                query,
                region="wt-wt",
                safesearch="moderate",
                max_results=max_results
            )


            # ==========================================
            # 3. Normalize results
            # ==========================================

            results = []

            for result in search_results:

                results.append({

                    "title": result.get(
                        "title",
                        ""
                    ),

                    "url": result.get(
                        "href",
                        ""
                    ),

                    "content": result.get(
                        "body",
                        ""
                    )

                })


            logger.info(
                "Web search completed | "
                "results=%s",
                len(results)
            )

            return results


        # ==============================================
        # 4. Error handling
        # ==============================================

        except Exception as error:

            logger.exception(
                "Web search failed | error=%s",
                error
            )

            raise AIServiceException(
                "Web search failed"
            ) from error