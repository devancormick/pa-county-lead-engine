# PA County Tax and Court Portal Lead Engine

Automated lead engine for scraping PA County Tax and Court portals using Python and Playwright.

## Features

- 🚀 Playwright-based scraping with bot detection bypass (playwright-stealth)
- 🗺️ Modular county selector mapping system
- 🔄 Easy to add new counties (3-5 at a time workflow)
- 📊 Structured data extraction with parsing logic
- 🛡️ Handles JavaScript-heavy sites (ArcGIS/DevNet)
- ⏱️ Configurable timeouts and retry logic

## Project Structure

```
pa-county-lead-engine/
├── main.py                 # Main entry point
├── counties/               # County-specific scrapers
│   ├── __init__.py
│   ├── county_base.py      # Base class for all counties
│   ├── county_registry.py  # Registry for county classes
│   └── template_county.py  # Template for new counties
├── utils/                  # Utility modules
│   ├── __init__.py
│   └── logger.py           # Logging setup
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

### 3. Verify Installation

```bash
python main.py
```

## Adding a New County

### Step 1: Copy the Template

```bash
cp counties/template_county.py counties/allegheny.py
```

### Step 2: Implement Required Methods

Edit the new file and implement:

1. **`county_name`** - Return the county name
2. **`portal_url`** - Return the base portal URL
3. **`navigate_to_search()`** - Navigate to search page
4. **`perform_search()`** - Fill form and execute search (CSS/XPath selectors go here)
5. **`extract_results()`** - Extract data from results page (Parsing logic goes here)

### Step 3: Map Selectors

In `perform_search()`, map the CSS/XPath selectors:

```python
async def perform_search(self, page: Page, search_params: Dict[str, Any]) -> None:
    property_id = search_params.get('property_id')
    
    # Map selectors - these are the key parts you need to identify
    await page.fill('input[name="propertyId"]', property_id)  # Replace with actual selector
    await page.click('button#search-btn')  # Replace with actual selector
    await page.wait_for_selector('.results-container')  # Replace with actual selector
```

### Step 4: Implement Parsing Logic

In `extract_results()`, implement data extraction:

```python
async def extract_results(self, page: Page) -> List[Dict[str, Any]]:
    results = []
    
    # Map result container selector
    result_items = await page.query_selector_all('.result-item')
    
    for item in result_items:
        # Map field selectors and extract data
        record = {
            'property_id': await item.query_selector('.property-id').inner_text(),
            'owner': await item.query_selector('.owner-name').inner_text(),
            'address': await item.query_selector('.property-address').inner_text(),
            'tax_amount': await item.query_selector('.tax-amt').inner_text(),
        }
        results.append(record)
    
    return results
```

### Step 5: Handle Special Cases

- **ArcGIS/DevNet Sites**: Override `wait_for_loading()` to wait for API responses
- **CAPTCHA**: Override `handle_captcha()` if the site has CAPTCHA
- **Pagination**: Add pagination logic in `extract_results()` if needed

## Usage

### Basic Usage

```python
import asyncio
from main import LeadEngine

async def scrape():
    engine = LeadEngine(headless=False)
    await engine.start()
    
    search_params = {
        'property_id': '123456789',
        # Add other parameters as needed
    }
    
    results = await engine.scrape_county('Allegheny', search_params)
    print(results)
    
    await engine.close()

asyncio.run(scrape())
```

### Batch Scraping

```python
counties = ['Allegheny', 'Philadelphia', 'Montgomery']
results = await engine.scrape_batch(counties, search_params)
```

## Selector Mapping Guide

When mapping selectors for a new county:

1. **Open DevTools** in the browser
2. **Inspect elements** to find unique selectors
3. **Test selectors** using `$('selector')` in console
4. **Prefer CSS selectors** over XPath when possible
5. **Use data attributes** if available (`[data-testid="..."]`)
6. **Handle dynamic content** - wait for elements to appear

### Example Selector Patterns

```python
# CSS Selectors
'input[name="propertyId"]'
'#search-button'
'.result-container .record-item'
'button[type="submit"]'

# XPath (when CSS isn't sufficient)
'//div[@class="results"]//tr'
'//button[contains(text(), "Search")]'
```

## ArcGIS/DevNet Sites

For JavaScript-heavy sites using ArcGIS or DevNet:

```python
async def wait_for_loading(self, page: Page, timeout: int = 30000) -> None:
    # Wait for API call to complete
    async with page.expect_response(lambda response: 'arcgis.com/query' in response.url):
        await page.wait_for_timeout(1000)
    
    # Wait for loading spinner to disappear
    await page.wait_for_selector('.esri-view-loading', state='hidden', timeout=timeout)
```

## Bot Detection Bypass

The engine uses `playwright-stealth` automatically. Additional settings in `main.py`:

```python
self.context = await self.browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    user_agent='Mozilla/5.0...',  # Realistic user agent
    locale='en-US',
    timezone_id='America/New_York',
)
```

## Workflow

1. **Receive 3-5 counties** assignment
2. **Create county files** using template
3. **Map selectors** and implement parsing logic
4. **Test locally** with sample data
5. **Submit for verification**
6. **Move to next batch** once approved

## Troubleshooting

### Selector Not Found
- Wait for element: `await page.wait_for_selector('selector')`
- Check if element is in iframe: `frame = page.frame('iframe-name')`

### Bot Detection
- Increase delays between actions
- Use `playwright-stealth` (already included)
- Rotate user agents if needed

### ArcGIS Loading Issues
- Monitor network requests in DevTools
- Wait for specific API endpoints to respond
- Use `page.wait_for_response()` for critical API calls

## Contributing

When adding a new county:

1. Follow the template structure
2. Document selector choices in comments
3. Test with multiple search parameters
4. Handle edge cases (no results, errors, etc.)

## License

Proprietary - Internal use only

