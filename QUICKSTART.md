# Quick Start Guide

## Setup (5 minutes)

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browser
```bash
playwright install chromium
```

### 3. Test Setup
```bash
python main.py
```

## Adding Your First County (15-30 minutes)

### Step 1: Copy Template
```bash
cp counties/template_county.py counties/my_county.py
```

### Step 2: Edit the County File

1. **Update class name and registration**:
```python
@CountyRegistry.register
class MyCounty(CountyBase):  # Replace MyCounty with actual county name
    @property
    def county_name(self) -> str:
        return "MyCounty"  # Replace with actual county name
    
    @property
    def portal_url(self) -> str:
        return "https://example.com/property-search"  # Replace with actual URL
```

2. **Implement `navigate_to_search()`**:
```python
async def navigate_to_search(self, page: Page, search_params: Dict[str, Any]) -> None:
    await page.goto(self.portal_url)
    # Add any additional navigation steps
    # Example: await page.click('text=Property Search')
```

3. **Implement `perform_search()`** - THIS IS WHERE YOU MAP SELECTORS:
```python
async def perform_search(self, page: Page, search_params: Dict[str, Any]) -> None:
    property_id = search_params.get('property_id')
    
    # Map your selectors here using DevTools
    await page.fill('input[name="propertyId"]', property_id)  # Replace selector
    await page.click('button#search-btn')  # Replace selector
    await page.wait_for_selector('.results')  # Replace selector
```

4. **Implement `extract_results()`** - THIS IS WHERE YOU ADD PARSING LOGIC:
```python
async def extract_results(self, page: Page) -> List[Dict[str, Any]]:
    results = []
    
    # Map result container selector
    result_items = await page.query_selector_all('.result-item')
    
    for item in result_items:
        record = {
            'property_id': await item.query_selector('.property-id').inner_text(),
            'owner': await item.query_selector('.owner').inner_text(),
            'address': await item.query_selector('.address').inner_text(),
            # Add more fields
        }
        results.append(record)
    
    return results
```

### Step 3: Test Your County
```python
# In main.py, update the county name
results = await engine.scrape_county('MyCounty', {
    'property_id': '123456789'
})
print(results)
```

## Finding Selectors (DevTools Method)

1. **Open the portal website** in Chrome/Firefox
2. **Open DevTools** (F12)
3. **Right-click element** → Inspect
4. **Find unique selector**:
   - Look for `id`, `name`, `data-*` attributes
   - Try CSS selector: `#id`, `.class`, `[name="value"]`
   - For complex cases, use XPath

### Testing Selectors in Console
```javascript
// Test CSS selector
$('input[name="propertyId"]')

// Test XPath
$x('//input[@name="propertyId"]')
```

## Common Selector Patterns

### Form Fields
```python
# By name attribute
await page.fill('input[name="propertyId"]', value)

# By ID
await page.fill('#property-id-input', value)

# By class with specific attributes
await page.fill('input.search-field[type="text"]', value)
```

### Buttons
```python
# By text content
await page.click('button:has-text("Search")')

# By ID
await page.click('#search-button')

# By type and class
await page.click('button[type="submit"].btn-primary')
```

### Results
```python
# All result items
result_items = await page.query_selector_all('.result-item')

# Specific field in each result
property_id = await item.query_selector('.property-id').inner_text()
```

## Handling ArcGIS/DevNet Sites

If the site uses ArcGIS or similar JavaScript-heavy framework:

```python
async def wait_for_loading(self, page: Page, timeout: int = 30000) -> None:
    # Wait for API response
    async with page.expect_response(lambda r: 'arcgis.com/query' in r.url):
        await page.wait_for_timeout(1000)
    
    # Wait for loading indicator
    await page.wait_for_selector('.esri-view-loading', state='hidden', timeout=timeout)
```

## Troubleshooting

### Selector Not Found
- **Wait for element**: `await page.wait_for_selector('selector')`
- **Check if in iframe**: `frame = page.frame('frame-name')`
- **Increase timeout**: `await page.wait_for_selector('selector', timeout=60000)`

### Bot Detection
- Already handled by `playwright-stealth`
- Add small delays if needed: `await page.wait_for_timeout(1000)`
- Use human-like interactions: `await page.click('selector', delay=100)`

### JavaScript-Heavy Sites
- Monitor network requests in DevTools
- Wait for specific API endpoints
- Use `page.wait_for_response()` for critical calls

## Verification Checklist

Before submitting a county:

- [ ] All selectors are mapped correctly
- [ ] Search works with different parameters
- [ ] Results are extracted correctly
- [ ] Handles edge cases (no results, errors)
- [ ] Pagination works (if applicable)
- [ ] Code is commented with actual selectors
- [ ] Tested with multiple search queries

## Next Steps

1. Test with real data
2. Handle edge cases
3. Add error handling
4. Submit for verification
5. Move to next batch of counties

