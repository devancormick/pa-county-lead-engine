# PA County Lead Engine - Project Summary

## Overview

This project is an automated lead engine for scraping PA County Tax and Court portals. It uses Python and Playwright to map CSS/XPath selectors and extract data from various county portals.

## Project Structure

```
pa-county-lead-engine/
├── main.py                      # Main entry point with LeadEngine class
├── config.example.py            # Configuration template
├── requirements.txt             # Python dependencies
├── README.md                    # Full documentation
├── QUICKSTART.md               # Quick start guide
├── PROJECT_SUMMARY.md          # This file
│
├── counties/                    # County-specific scrapers
│   ├── __init__.py
│   ├── county_base.py          # Base class for all counties
│   ├── county_registry.py      # Registry to manage counties
│   ├── template_county.py      # Template for new counties
│   └── example_allegheny.py    # Example implementation
│
└── utils/                       # Utility modules
    ├── __init__.py
    └── logger.py               # Logging setup
```

## Key Features

✅ **Playwright-Based Scraping** - Uses Playwright for browser automation  
✅ **Bot Detection Bypass** - Integrated playwright-stealth for anti-bot bypass  
✅ **JavaScript-Heavy Sites** - Handles ArcGIS/DevNet sites  
✅ **Modular Architecture** - Easy to add new counties  
✅ **Template System** - Quick county implementation using templates  
✅ **Registry Pattern** - Centralized county management  

## Workflow

1. **Receive Assignment** - Get 3-5 counties to implement
2. **Create County File** - Copy `template_county.py` and rename
3. **Map Selectors** - Fill in CSS/XPath selectors in `perform_search()`
4. **Implement Parsing** - Add data extraction logic in `extract_results()`
5. **Test & Verify** - Test with real data
6. **Submit** - Submit for verification
7. **Next Batch** - Move to next set of counties

## Implementation Guide

### Step 1: Create County File

```bash
cp counties/template_county.py counties/allegheny.py
```

### Step 2: Update Class

```python
@CountyRegistry.register
class AlleghenyCounty(CountyBase):
    @property
    def county_name(self) -> str:
        return "Allegheny"
    
    @property
    def portal_url(self) -> str:
        return "https://alleghenycounty.us/property-search"
```

### Step 3: Map Selectors (KEY PART)

```python
async def perform_search(self, page: Page, search_params: Dict[str, Any]) -> None:
    property_id = search_params.get('property_id')
    
    # Map actual selectors using DevTools
    await page.fill('input[name="propertyId"]', property_id)  # TODO: Update selector
    await page.click('button#search-btn')  # TODO: Update selector
    await page.wait_for_selector('.results-container')  # TODO: Update selector
```

### Step 4: Implement Parsing Logic (KEY PART)

```python
async def extract_results(self, page: Page) -> List[Dict[str, Any]]:
    results = []
    result_items = await page.query_selector_all('.result-item')  # TODO: Update selector
    
    for item in result_items:
        record = {
            'property_id': await item.query_selector('.property-id').inner_text(),
            'owner': await item.query_selector('.owner-name').inner_text(),
            # TODO: Add more fields with actual selectors
        }
        results.append(record)
    
    return results
```

## Finding Selectors

1. **Open DevTools** (F12)
2. **Inspect Element** - Right-click element → Inspect
3. **Find Unique Selector** - Look for `id`, `name`, `data-*` attributes
4. **Test in Console** - Use `$('selector')` or `$x('xpath')`

### Common Selector Patterns

```python
# CSS Selectors
'input[name="propertyId"]'      # By name attribute
'#property-id-input'            # By ID
'.search-field[type="text"]'    # By class and attribute

# XPath (when CSS isn't sufficient)
'//input[@name="propertyId"]'   # By attribute
'//button[contains(text(), "Search")]'  # By text content
```

## Handling Special Cases

### ArcGIS/DevNet Sites

```python
async def wait_for_loading(self, page: Page, timeout: int = 30000) -> None:
    # Wait for API response
    async with page.expect_response(lambda r: 'arcgis.com/query' in r.url):
        await page.wait_for_timeout(1000)
    
    # Wait for loading indicator
    await page.wait_for_selector('.esri-view-loading', state='hidden', timeout=timeout)
```

### CAPTCHA Handling

```python
async def handle_captcha(self, page: Page) -> bool:
    captcha = await page.query_selector('.g-recaptcha')
    if captcha:
        logger.warning("CAPTCHA detected - manual intervention may be needed")
        await page.wait_for_timeout(30000)  # Wait for manual solve
        return True
    return False
```

## Usage

### Basic Usage

```python
import asyncio
from main import LeadEngine

async def scrape():
    engine = LeadEngine(headless=False)
    await engine.start()
    
    results = await engine.scrape_county('Allegheny', {
        'property_id': '123456789'
    })
    
    print(results)
    await engine.close()

asyncio.run(scrape())
```

### Batch Scraping

```python
counties = ['Allegheny', 'Philadelphia', 'Montgomery']
results = await engine.scrape_batch(counties, search_params)
```

## Budget Considerations

- **$15–$25 per county** (negotiable based on speed)
- Focus on **speed and accuracy** of selector mapping
- **Reusable code** reduces time for similar portals

## Verification Checklist

Before submitting a county implementation:

- [ ] All selectors are correctly mapped
- [ ] Search works with different parameters
- [ ] Results are extracted correctly
- [ ] Handles edge cases (no results, errors)
- [ ] Pagination works (if applicable)
- [ ] Code is well-commented with actual selectors
- [ ] Tested with multiple search queries
- [ ] Handles JavaScript-heavy sites properly

## Next Steps

1. **Setup** - Install dependencies and Playwright browsers
2. **Choose Counties** - Select 3-5 counties for first batch
3. **Implement** - Create county files using template
4. **Map Selectors** - Use DevTools to find selectors
5. **Test** - Verify with real data
6. **Submit** - Send for verification

## Troubleshooting

### Selector Not Found
- Wait for element: `await page.wait_for_selector('selector')`
- Check if in iframe: `frame = page.frame('iframe-name')`
- Increase timeout: `await page.wait_for_selector('selector', timeout=60000)`

### Bot Detection
- Already handled by `playwright-stealth`
- Add delays if needed: `await page.wait_for_timeout(1000)`

### ArcGIS Loading Issues
- Monitor network requests in DevTools
- Wait for specific API endpoints
- Use `page.wait_for_response()` for critical calls

## Documentation

- **README.md** - Full documentation
- **QUICKSTART.md** - Quick start guide
- **template_county.py** - Template with comments
- **example_allegheny.py** - Example implementation

## Support

For questions or issues:
1. Check documentation in README.md and QUICKSTART.md
2. Review example_allegheny.py for reference
3. Use template_county.py as starting point

