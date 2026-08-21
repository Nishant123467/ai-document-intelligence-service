import logging

from app.services.web_search_service import WebSearchService


logger = logging.getLogger(__name__)


class WebSearchTool:

    def __init__(self):

        self.search_service = WebSearchService()

        logger.info(
            "WebSearchTool initialized"
        )


    def run(
        self,
        query: str
    ):

        logger.info(
            "WebSearchTool called | query=%s",
            query
        )

        return self.search_service.search(
            query=query,
            max_results=5
        )