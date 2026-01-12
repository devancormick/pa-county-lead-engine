"""
Basic test script to verify the project setup
"""
import asyncio
import sys
from main import LeadEngine, CountyRegistry
from utils.logger import setup_logger

logger = setup_logger(__name__)


async def test_basic_setup():
    """Test basic engine setup and browser launch"""
    logger.info("=" * 50)
    logger.info("Testing PA County Lead Engine Setup")
    logger.info("=" * 50)
    
    # Test 1: Check dependencies
    logger.info("\n[Test 1] Checking dependencies...")
    try:
        from playwright.async_api import async_playwright
        logger.info("[OK] Playwright imported successfully")
    except ImportError as e:
        logger.error(f"[FAIL] Playwright import failed: {e}")
        return False
    
    try:
        from playwright_stealth import Stealth
        logger.info("[OK] playwright-stealth imported successfully")
    except ImportError as e:
        logger.warning(f"⚠ playwright-stealth import failed: {e}")
    
    # Test 2: Check county registry
    logger.info("\n[Test 2] Checking county registry...")
    counties = CountyRegistry.list_counties()
    if counties:
        logger.info(f"[OK] Found {len(counties)} registered counties: {', '.join(counties)}")
    else:
        logger.info("[INFO] No counties registered yet (this is expected for a new project)")
    
    # Test 3: Test browser launch
    logger.info("\n[Test 3] Testing browser launch...")
    engine = LeadEngine(headless=True)
    
    try:
        await engine.start()
        logger.info("[OK] Browser started successfully")
        
        # Test 4: Test page creation
        logger.info("\n[Test 4] Testing page creation with stealth...")
        page = await engine.create_page()
        logger.info("[OK] Page created with stealth settings")
        
        # Test 5: Test navigation
        logger.info("\n[Test 5] Testing basic navigation...")
        await page.goto('https://example.com')
        title = await page.title()
        logger.info(f"[OK] Successfully navigated to example.com (title: {title})")
        
        await page.close()
        
        await engine.close()
        logger.info("[OK] Browser closed successfully")
        
        logger.info("\n" + "=" * 50)
        logger.info("All tests passed! [SUCCESS]")
        logger.info("=" * 50)
        return True
        
    except Exception as e:
        logger.error(f"[FAIL] Test failed: {str(e)}", exc_info=True)
        try:
            await engine.close()
        except:
            pass
        return False


if __name__ == '__main__':
    success = asyncio.run(test_basic_setup())
    sys.exit(0 if success else 1)

