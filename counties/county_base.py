"""
Base class for county portal scrapers
Each county implementation should inherit from this class
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any
from playwright.async_api import Page
import logging

logger = logging.getLogger(__name__)


class CountyBase(ABC):
    """Base class for all county scrapers"""
    
    @property
    @abstractmethod
    def county_name(self) -> str:
        """Return the county name"""
        pass
    
    @property
    @abstractmethod
    def portal_url(self) -> str:
        """Return the base URL for the county portal"""
        pass
    
    @abstractmethod
    async def navigate_to_search(self, page: Page, search_params: Dict[str, Any]) -> None:
        """
        Navigate to the search page and set up search parameters
        
        Args:
            page: Playwright page object
            search_params: Dictionary of search parameters
        """
        pass
    
    @abstractmethod
    async def perform_search(self, page: Page, search_params: Dict[str, Any]) -> None:
        """
        Execute the search
        
        Args:
            page: Playwright page object
            search_params: Dictionary of search parameters
        """
        pass
    
    @abstractmethod
    async def extract_results(self, page: Page) -> List[Dict[str, Any]]:
        """
        Extract results from the search results page
        
        Args:
            page: Playwright page object
            
        Returns:
            List of extracted records (dictionaries)
        """
        pass
    
    async def handle_captcha(self, page: Page) -> bool:
        """
        Handle CAPTCHA if present. Override in county class if needed.
        
        Args:
            page: Playwright page object
            
        Returns:
            True if CAPTCHA was handled, False otherwise
        """
        # Default implementation - no CAPTCHA handling
        return False
    
    async def wait_for_loading(self, page: Page, timeout: int = 30000) -> None:
        """
        Wait for page/API loading to complete. Override in county class if needed.
        
        Args:
            page: Playwright page object
            timeout: Maximum time to wait in milliseconds
        """
        # Default: wait for network to be idle
        try:
            await page.wait_for_load_state('networkidle', timeout=timeout)
        except Exception:
            # If networkidle times out, wait a bit more for JS-heavy sites
            await page.wait_for_timeout(2000)
    
    async def scrape(self, page: Page, search_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Main scraping method - orchestrates the full scrape process
        
        Args:
            page: Playwright page object
            search_params: Dictionary of search parameters
            
        Returns:
            List of extracted records
        """
        try:
            # Step 1: Navigate to search page
            logger.info(f"Navigating to {self.county_name} portal...")
            await self.navigate_to_search(page, search_params)
            await self.wait_for_loading(page)
            
            # Step 2: Handle CAPTCHA if needed
            await self.handle_captcha(page)
            
            # Step 3: Perform search
            logger.info(f"Performing search on {self.county_name}...")
            await self.perform_search(page, search_params)
            await self.wait_for_loading(page)
            
            # Step 4: Extract results
            logger.info(f"Extracting results from {self.county_name}...")
            results = await self.extract_results(page)
            
            return results
            
        except Exception as e:
            logger.error(f"Error during scrape for {self.county_name}: {str(e)}")
            raise

