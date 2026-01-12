"""
Configuration file for PA County Lead Engine
Copy this to config.py and update with your settings
"""
from typing import Dict, List

# County assignments (3-5 counties per batch)
COUNTY_ASSIGNMENTS = {
    'batch_1': [
        # 'Allegheny',
        # 'Philadelphia',
        # 'Montgomery',
        # Add county names as they are implemented
    ],
    'batch_2': [
        # 'Delaware',
        # 'Bucks',
        # 'Chester',
    ],
}

# Search parameters template
# These will be passed to each county scraper
SEARCH_PARAMS_TEMPLATE = {
    'property_id': None,  # Example: '123456789'
    'owner_name': None,   # Example: 'John Smith'
    'address': None,      # Example: '123 Main St'
    # Add other search parameters as needed
}

# Engine settings
ENGINE_CONFIG = {
    'headless': True,      # Set to False for debugging
    'timeout': 30000,      # Default timeout in milliseconds
    'delay_between_counties': 2000,  # Delay in milliseconds between counties
}

# Logging settings
LOG_CONFIG = {
    'level': 'INFO',       # DEBUG, INFO, WARNING, ERROR
    'file': 'logs/engine.log',  # Set to None to disable file logging
}

