"""
Registry for county scrapers
Add new county classes here to register them
"""
from typing import Dict, Type
from counties.county_base import CountyBase

# Import county implementations
# from counties.allegheny import AlleghenyCounty
# from counties.philadelphia import PhiladelphiaCounty
# Add more imports as counties are implemented


class CountyRegistry:
    """Registry to map county names to their scraper classes"""
    
    _counties: Dict[str, Type[CountyBase]] = {}
    
    @classmethod
    def register(cls, county_class: Type[CountyBase]):
        """Register a county scraper class"""
        instance = county_class()
        cls._counties[instance.county_name] = county_class
        return county_class
    
    @classmethod
    def get_county(cls, county_name: str) -> Type[CountyBase]:
        """Get county scraper class by name"""
        return cls._counties.get(county_name)
    
    @classmethod
    def list_counties(cls) -> list:
        """List all registered counties"""
        return list(cls._counties.keys())
    
    @classmethod
    def is_registered(cls, county_name: str) -> bool:
        """Check if a county is registered"""
        return county_name in cls._counties


# Auto-register counties when they're imported
# Example:
# @CountyRegistry.register
# class AlleghenyCounty(CountyBase):
#     ...

