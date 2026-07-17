"""Data extractor service for processing and structuring crawled data."""

import re
from typing import Dict, List, Optional
from loguru import logger

class DataExtractorService:
    """Service for extracting and structuring data from crawled websites."""
    
    def extract_company_data(self, crawl_result: Dict, base_data: Dict = None) -> Dict:
        """
        Extract and structure company data from crawl result.
        
        Args:
            crawl_result: Raw crawl result from WebCrawlerService
            base_data: Base company data from Google Maps
            
        Returns:
            Structured company data dictionary
        """
        logger.info("Extracting company data from crawl result")
        
        company_data = {
            'name': None,
            'description': None,
            'website': crawl_result.get('url'),
            'phone': None,
            'emails': [],
            'address': None,
            'contact_page': crawl_result.get('contact_page'),
            'products': [],
            'services': [],
            'certifications': [],
            'countries_served': [],
            'social_links': {},
            'manufacturing_capability': None,
            'oem_odm_available': None,
            'private_label_available': None
        }
        
        # Copy base data if provided
        if base_data:
            company_data['name'] = base_data.get('name')
            company_data['address'] = base_data.get('address')
            company_data['phone'] = base_data.get('phone')
            company_data['website'] = base_data.get('website') or crawl_result.get('url')
        
        # Get homepage content for primary extraction
        homepage_content = crawl_result.get('raw_content', {}).get(crawl_result.get('url'), {})
        
        # Extract company name
        if not company_data['name']:
            company_data['name'] = self._extract_company_name(homepage_content, crawl_result)
        
        # Extract description
        company_data['description'] = self._extract_description(homepage_content, crawl_result)
        
        # Process emails
        company_data['emails'] = crawl_result.get('emails', [])
        
        # Process phones
        company_data['phones'] = crawl_result.get('phones', [])
        if company_data['phone'] is None and company_data['phones']:
            company_data['phone'] = company_data['phones'][0]
        
        # Process products
        company_data['products'] = self._process_products(crawl_result.get('products', []))
        
        # Process services
        company_data['services'] = self._process_services(crawl_result.get('services', []))
        
        # Process certifications
        company_data['certifications'] = crawl_result.get('certifications', [])
        
        # Process countries
        company_data['countries_served'] = crawl_result.get('countries', [])
        
        # Process social links
        company_data['social_links'] = crawl_result.get('social_links', {})
        
        # Extract additional business information
        self._extract_business_info(company_data, crawl_result)
        
        return company_data
    
    def _extract_company_name(self, homepage_content: Dict, crawl_result: Dict) -> Optional[str]:
        """Extract company name from homepage."""
        # Try title first
        title = homepage_content.get('title', '')
        if title:
            # Clean up common patterns
            title = re.sub(r'\s*[-|]\s*.*$', '', title)
            title = re.sub(r'\s*[-_]\s*Official\s*Website.*$', '', title, flags=re.I)
            title = title.strip()
            if len(title) > 2 and len(title) < 100:
                return title
        
        # Try to find logo alt text or company mentions
        # This would require additional HTML parsing in production
        
        return None
    
    def _extract_description(self, homepage_content: Dict, crawl_result: Dict) -> Optional[str]:
        """Extract business description."""
        # Try meta description
        meta_desc = homepage_content.get('meta_description', '')
        if meta_desc and len(meta_desc) > 20:
            return meta_desc
        
        # Try to find about section in content
        content = homepage_content.get('content', '')
        
        # Look for about-related keywords
        about_patterns = [
            r'(?:about|company|overview|who\s*we\s*are)[:\s]+([^\.]{100,500})',
            r'(?:specialize|focus|provide|offer)[:\s]+([^\.]{100,500})'
        ]
        
        for pattern in about_patterns:
            match = re.search(pattern, content, re.I)
            if match:
                return match.group(1).strip()
        
        # Return first substantial paragraph if available
        if len(content) > 100:
            sentences = re.split(r'[.!?]+', content)
            for sentence in sentences:
                if len(sentence.strip()) > 50:
                    return sentence.strip()[:500]
        
        return None
    
    def _process_products(self, products: List[Dict]) -> List[Dict]:
        """Process and clean product data."""
        processed = []
        seen_names = set()
        
        for product in products:
            name = product.get('name', '').strip()
            if name and name not in seen_names:
                seen_names.add(name)
                processed.append({
                    'name': name,
                    'description': product.get('description', '').strip(),
                    'category': self._categorize_product(name),
                    'material': self._extract_material(name + ' ' + product.get('description', '')),
                    'applications': self._extract_applications(name + ' ' + product.get('description', ''))
                })
        
        return processed[:50]  # Limit to 50 products
    
    def _process_services(self, services: List[Dict]) -> List[Dict]:
        """Process and clean service data."""
        processed = []
        seen_names = set()
        
        for service in services:
            name = service.get('name', '').strip()
            if name and name not in seen_names:
                seen_names.add(name)
                processed.append({
                    'name': name,
                    'description': service.get('description', '').strip(),
                    'category': self._categorize_service(name)
                })
        
        return processed[:50]  # Limit to 50 services
    
    def _categorize_product(self, name: str) -> Optional[str]:
        """Categorize a product based on its name."""
        name_lower = name.lower()
        
        categories = {
            'electronic': ['electronic', 'circuit', 'sensor', 'controller', 'pcb', 'led', 'display', 'battery'],
            'mechanical': ['gear', 'bearing', 'valve', 'pump', 'motor', 'cylinder', 'shaft', 'housing'],
            'metal': ['steel', 'aluminum', 'copper', 'iron', 'metal', 'alloy', 'pipe', 'tube', 'sheet'],
            'plastic': ['plastic', 'polymer', 'resin', 'molding', 'injection', 'extrusion'],
            'chemical': ['chemical', 'solvent', 'coating', 'adhesive', 'paint', 'ink'],
            'textile': ['fabric', 'textile', 'yarn', 'fiber', 'garment', 'clothing'],
            'food': ['food', 'beverage', 'snack', 'ingredient', 'additive'],
            'automotive': ['automotive', 'vehicle', 'car', 'truck', 'tire', 'engine']
        }
        
        for category, keywords in categories.items():
            if any(kw in name_lower for kw in keywords):
                return category
        
        return 'general'
    
    def _categorize_service(self, name: str) -> Optional[str]:
        """Categorize a service based on its name."""
        name_lower = name.lower()
        
        categories = {
            'manufacturing': ['manufacturing', 'production', 'fabrication', 'assembly', 'machining'],
            'design': ['design', 'engineering', 'prototyping', 'r&d', 'development'],
            'consulting': ['consulting', 'advisory', 'strategy', 'planning'],
            'maintenance': ['maintenance', 'repair', 'service', 'support'],
            'logistics': ['logistics', 'shipping', 'delivery', 'transport', 'freight'],
            'quality': ['quality', 'testing', 'inspection', 'certification']
        }
        
        for category, keywords in categories.items():
            if any(kw in name_lower for kw in keywords):
                return category
        
        return 'general'
    
    def _extract_material(self, text: str) -> Optional[str]:
        """Extract material information from text."""
        materials = [
            'stainless steel', 'carbon steel', 'aluminum', 'copper', 'brass',
            'plastic', 'rubber', 'ceramic', 'glass', 'wood', 'titanium',
            'polypropylene', 'polyethylene', 'nylon', 'pvc', 'abs'
        ]
        
        text_lower = text.lower()
        for material in materials:
            if material in text_lower:
                return material.title()
        
        return None
    
    def _extract_applications(self, text: str) -> Optional[str]:
        """Extract application information from text."""
        # Look for common application patterns
        pattern = r'(?:used\s+for|application|used\s+in|suitable\s+for)[:\s]+([^\.,]{10,200})'
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1).strip()
        
        return None
    
    def _extract_business_info(self, company_data: Dict, crawl_result: Dict):
        """Extract additional business information."""
        # Combine all content for analysis
        all_content = ' '.join([
            crawl_result.get('url', ''),
            company_data.get('description', ''),
            ' '.join([p.get('name', '') + ' ' + p.get('description', '') for p in company_data.get('products', [])]),
            ' '.join([s.get('name', '') + ' ' + s.get('description', '') for s in company_data.get('services', [])])
        ])
        
        # Extract OEM/ODM capability
        oem_patterns = [
            r'oem\s*(?:available|services?)?',
            r'odm\s*(?:available|services?)?',
            r'custom\s*(?:manufacturing|production)',
            r'tailor\s*made',
            r'bespoke'
        ]
        
        for pattern in oem_patterns:
            if re.search(pattern, all_content, re.I):
                company_data['oem_odm_available'] = True
                break
        
        # Extract private label
        if re.search(r'private\s*label', all_content, re.I):
            company_data['private_label_available'] = True
        
        # Extract manufacturing capability indicators
        mfg_patterns = [
            r'factory', r'manufacturing', r'production\s*facility',
            r'production\s*capacity', r'monthly\s*output', r'annual\s*capacity'
        ]
        
        for pattern in mfg_patterns:
            if re.search(pattern, all_content, re.I):
                company_data['manufacturing_capability'] = 'manufacturing'
                break
