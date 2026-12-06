"""OpenFDA API client adapter - concrete implementation of FDAClient port."""

import logging
import httpx
from typing import Dict, Any, Optional, List

from src.application.ports.outbound.fda_client import FDAClient
from src.config.settings import settings

logger = logging.getLogger(__name__)


class OpenFDAClient(FDAClient):
    """
    OpenFDA API adapter implementing the FDAClient port.

    Uses a reusable httpx.AsyncClient for connection pooling and better resource management.
    """

    BASE_URL = "https://api.fda.gov"
    DEFAULT_TIMEOUT = 10.0

    def __init__(self, api_key: Optional[str] = None, timeout: float = DEFAULT_TIMEOUT):
        """
        Initialize OpenFDA client.

        Args:
            api_key: OpenFDA API key (optional, increases rate limits)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or settings.OPENFDA_API_KEY
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
        logger.info(f"OpenFDA client initialized (API key: {'present' if self.api_key else 'not set'})")

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create the shared HTTP client for connection pooling."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client

    async def close(self):
        """Close the HTTP client. Should be called during application shutdown."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            logger.info("OpenFDA client HTTP connection closed")

    async def query_adverse_events(
        self,
        drug_name: str,
        limit: int = 10,
        skip: int = 0
    ) -> Dict[str, Any]:
        """
        Query OpenFDA adverse events for a drug.

        """
        endpoint = f"{self.BASE_URL}/drug/event.json"

        # Build search query - look for drug in patient.drug.medicinalproduct
        # TODO: Consider searching openfda.generic_name or openfda.brand_name for better coverage
        search_query = f'patient.drug.medicinalproduct:"{drug_name}"'

        params: Dict[str, Any] = {
            "search": search_query,
            "limit": min(limit, 100),  # API max is 100
        }

        if skip > 0:
            params["skip"] = skip

        # Add API key if available
        if self.api_key:
            params["api_key"] = self.api_key

        try:
            client = await self._get_client()
            logger.debug(f"Querying OpenFDA for drug: {drug_name} (limit={limit}, skip={skip})")
            response = await client.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()

            total_results = data.get("meta", {}).get("results", {}).get("total", 0)
            logger.info(f"OpenFDA query successful: {drug_name} → {total_results} total adverse events")
            return data

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.warning(f"No OpenFDA adverse event data found for drug: {drug_name}")
                return {"error": "not_found", "drug": drug_name, "meta": {}, "results": []}
            elif e.response.status_code == 429:
                logger.error(f"OpenFDA rate limit exceeded for {drug_name}")
                return {"error": "rate_limit", "drug": drug_name, "meta": {}, "results": []}
            elif e.response.status_code in (500, 502, 503):
                logger.error(f"OpenFDA upstream error ({e.response.status_code}) for {drug_name}")
                return {"error": "upstream_error", "drug": drug_name, "status_code": e.response.status_code, "meta": {}, "results": []}
            else:
                logger.error(f"OpenFDA API error for {drug_name}: {e.response.status_code} - {e.response.text}")
                return {"error": "api_error", "drug": drug_name, "status_code": e.response.status_code, "meta": {}, "results": []}
        except httpx.TimeoutException as e:
            logger.error(f"OpenFDA API timeout for {drug_name}: {e}")
            return {"error": "timeout", "drug": drug_name, "meta": {}, "results": []}
        except httpx.ConnectError as e:
            logger.error(f"OpenFDA connection error for {drug_name}: {e}")
            return {"error": "connection_error", "drug": drug_name, "meta": {}, "results": []}
        except Exception as e:
            logger.error(f"Unexpected error querying OpenFDA for {drug_name}: {e}")
            return {"error": "unexpected_error", "drug": drug_name, "message": str(e), "meta": {}, "results": []}

    async def extract_adverse_reactions(self, drug_name: str, limit: int = 10) -> List[str]:
        """
        Extract unique adverse reaction terms from OpenFDA adverse event reports.
        """
        # Fetch more events to ensure we capture diverse reactions
        data = await self.query_adverse_events(drug_name, limit=min(limit, 100))

        if "error" in data or not data.get("results"):
            return []

        # Use dict.fromkeys() to preserve insertion order while removing duplicates
        reactions = dict.fromkeys(
            reaction.get("reactionmeddrapt")
            for result in data["results"]  # Process ALL results, not just first 5
            for reaction in result.get("patient", {}).get("reaction", [])
            if reaction.get("reactionmeddrapt")
        )

        # Return up to limit unique reactions
        return list(reactions)[:limit]

    async def get_drug_label(self, drug_name: str) -> Dict[str, Any]:
        """
        Retrieve drug label information (warnings, indications, etc.).

        Args:
            drug_name: Drug name (brand or generic)

        Returns:
            Dictionary with drug label data or error information
        """
        endpoint = f"{self.BASE_URL}/drug/label.json"

        params: Dict[str, Any] = {
            "search": f'openfda.brand_name:"{drug_name}" OR openfda.generic_name:"{drug_name}"',
            "limit": 1
        }

        if self.api_key:
            params["api_key"] = self.api_key

        try:
            client = await self._get_client()
            logger.debug(f"Querying OpenFDA drug label for: {drug_name}")
            response = await client.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()

            logger.info(f"OpenFDA drug label query successful for: {drug_name}")
            return data

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.warning(f"No OpenFDA drug label found for: {drug_name}")
                return {"error": "not_found", "drug": drug_name, "results": []}
            elif e.response.status_code == 429:
                logger.error(f"OpenFDA rate limit exceeded for drug label: {drug_name}")
                return {"error": "rate_limit", "drug": drug_name, "results": []}
            elif e.response.status_code in (500, 502, 503):
                logger.error(f"OpenFDA upstream error ({e.response.status_code}) for drug label: {drug_name}")
                return {"error": "upstream_error", "drug": drug_name, "status_code": e.response.status_code, "results": []}
            else:
                logger.error(f"OpenFDA API error for drug label {drug_name}: {e.response.status_code}")
                return {"error": "api_error", "drug": drug_name, "status_code": e.response.status_code, "results": []}
        except httpx.TimeoutException as e:
            logger.error(f"OpenFDA API timeout for drug label {drug_name}: {e}")
            return {"error": "timeout", "drug": drug_name, "results": []}
        except httpx.ConnectError as e:
            logger.error(f"OpenFDA connection error for drug label {drug_name}: {e}")
            return {"error": "connection_error", "drug": drug_name, "results": []}
        except Exception as e:
            logger.error(f"Unexpected error querying OpenFDA drug label for {drug_name}: {e}")
            return {"error": "unexpected_error", "drug": drug_name, "message": str(e), "results": []}
