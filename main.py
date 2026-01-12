"""
PA County Tax and Court Portal Lead Engine
Main entry point for automated data extraction
"""
import asyncio
import json
import logging
from typing import Dict, List, Optional
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

try:
    from playwright_stealth import Stealth
    HAS_STEALTH = True
except ImportError:
    HAS_STEALTH = False
    import warnings
    warnings.warn("playwright-stealth not installed. Bot detection bypass may not work.")

from counties.county_base import CountyBase
from counties.county_registry import CountyRegistry
from utils.logger import setup_logger

logger = setup_logger(__name__)


class LeadEngine:
    """Main engine for scraping PA County portals"""
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        """
        Initialize the lead engine
        
        Args:
            headless: Run browser in headless mode
            timeout: Page navigation timeout in milliseconds
        """
        self.headless = headless
        self.timeout = timeout
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        
    async def start(self):
        """Start the browser and create context"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
            ]
        )
        
        # Create context with realistic settings
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
        )
        
        logger.info("Browser started successfully")
        
    async def close(self):
        """Close browser and cleanup"""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            logger.info("Browser closed")
        except Exception as e:
            logger.warning(f"Error during cleanup: {str(e)}")
        
    async def create_page(self) -> Page:
        """Create a new page with stealth settings"""
        if not self.context:
            raise RuntimeError("Browser context not initialized. Call start() first.")
            
        page = await self.context.new_page()
        
        # Apply stealth settings
        if HAS_STEALTH:
            stealth = Stealth()
            await stealth.apply_stealth_async(page)
        
        # Set default timeout
        page.set_default_timeout(self.timeout)
        
        return page
    
    async def scrape_county(
        self, 
        county_name: str, 
        search_params: Dict[str, any]
    ) -> List[Dict[str, any]]:
        """
        Scrape a specific county portal
        
        Args:
            county_name: Name of the county (e.g., 'Allegheny', 'Philadelphia')
            search_params: Search parameters specific to the county
            
        Returns:
            List of extracted records
        """
        county_class = CountyRegistry.get_county(county_name)
        if not county_class:
            raise ValueError(f"County '{county_name}' not found in registry")
            
        county_instance = county_class()
        page = await self.create_page()
        
        try:
            logger.info(f"Scraping {county_name} county with params: {search_params}")
            results = await county_instance.scrape(page, search_params)
            logger.info(f"Extracted {len(results)} records from {county_name}")
            return results
        except Exception as e:
            logger.error(f"Error scraping {county_name}: {str(e)}", exc_info=True)
            raise
        finally:
            await page.close()
    
    async def scrape_batch(
        self, 
        counties: List[str], 
        search_params: Dict[str, any]
    ) -> Dict[str, List[Dict[str, any]]]:
        """
        Scrape multiple counties in batch
        
        Args:
            counties: List of county names to scrape
            search_params: Search parameters (will be applied to all counties)
            
        Returns:
            Dictionary mapping county names to their results
        """
        results = {}
        
        for county in counties:
            try:
                county_results = await self.scrape_county(county, search_params)
                results[county] = county_results
            except Exception as e:
                logger.error(f"Failed to scrape {county}: {str(e)}")
                results[county] = []
                
        return results


async def main():
    """Example usage"""
    engine = LeadEngine(headless=False)  # Set to True for production
    
    try:
        await engine.start()
        
        # Example: Scrape a county (uncomment when counties are implemented)
        # search_params = {
        #     'property_id': '123456789',
        #     # Add other search parameters as needed
        # }
        
        # Uncomment and update when you have implemented a county:
        # results = await engine.scrape_county('Allegheny', search_params)
        # print(json.dumps(results, indent=2))
        
        # List available counties
        available_counties = CountyRegistry.list_counties()
        if available_counties:
            logger.info(f"Available counties: {', '.join(available_counties)}")
        else:
            logger.info("No counties registered yet. Create a county file using template_county.py")
        
    except Exception as e:
        logger.error(f"Error in main: {str(e)}", exc_info=True)
    finally:
        await engine.close()


if __name__ == '__main__':
    asyncio.run(main())

