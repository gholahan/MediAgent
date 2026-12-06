"""Port (interface) for FDA drug safety data access."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class FDAClient(ABC):
    """
    Abstract port for FDA drug safety and adverse event data access.
    """

    @abstractmethod
    async def query_adverse_events(
        self,
        drug_name: str,
        limit: int = 10,
        skip: int = 0
    ) -> Dict[str, Any]:
        """
        Query adverse events for a specific drug.
        """
        pass

    @abstractmethod
    async def extract_adverse_reactions(
        self,
        drug_name: str,
        limit: int = 10
    ) -> List[str]:
        """
        Extract unique adverse reactions for a drug.

        Args:
            drug_name: Drug name
            limit: Maximum number of unique reactions to return

        Returns:
            List of unique adverse reaction terms
        """
        pass

    @abstractmethod
    async def get_drug_label(self, drug_name: str) -> Dict[str, Any]:
        """
        Retrieve drug label information.

        Args:
            drug_name: Drug name

        Returns:
            Drug label data with warnings, indications, etc.
        """
        pass
