"""Web crawler service for scraping company websites."""

import re
import json
import time
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from loguru import logger

class WebCrawlerService:
    """Service for crawling company websites."""
    
    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        max_depth: int = 2,
        user_agent: str = None
    ):
        """Initialize the web crawler service."""
        self.timeout = timeout
        self.max_retries = max_retries
        self.max_depth = max_depth
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        
        # Setup session with retry logic
        self.session = requests.Session()
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Pages to always crawl
        self.pages_to_crawl = [
            "",
            "/",
            "/about",
            "/about-us",
            "/aboutus",
            "/contact",
            "/contact-us",
            "/contactus",
            "/products",
            "/product",
            "/our-products",
            "/services",
            "/service",
            "/our-services"
        ]
        
        # Pages to skip
        self.pages_to_skip = [
            "/blog",
            "/news",
            "/careers",
            "/jobs",
            "/privacy",
            "/terms",
            "/cookies",
            "/sitemap",
            "/sitemap.xml",
            "/robots.txt",
            "/feed",
            "/rss"
        ]
        
    def crawl_website(self, url: str) -> Dict:
        """
        Crawl a website and extract relevant information.
        
        Args:
            url: Website URL to crawl
            
        Returns:
            Dictionary with crawled data
        """
        logger.info(f"Starting crawl of: {url}")
        
        # Normalize URL
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        parsed_url = urlparse(url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        result = {
            'url': url,
            'pages_crawled': [],
            'emails': [],
            'phones': [],
            'company_name': None,
            'description': None,
            'products': [],
            'services': [],
            'certifications': [],
            'countries': [],
            'social_links': {},
            'contact_page': None,
            'raw_content': {},
            'error': None
        }
        
        visited_urls: Set[str] = set()
        
        try:
            # First, try to get the homepage
            homepage_content = self._fetch_page(url)
            if homepage_content:
                self._process_page(homepage_content, url, result, visited_urls)
            
            # Then crawl key pages
            for page_path in self.pages_to_crawl:
                full_url = urljoin(base_url, page_path)
                if full_url not in visited_urls:
                    content = self._fetch_page(full_url)
                    if content:
                        self._process_page(content, full_url, result, visited_urls)
                        if self._is_contact_page(full_url):
                            result['contact_page'] = full_url
            
            # Extract company name from homepage
            if not result['company_name'] and url in result['raw_content']:
                result['company_name'] = self._extract_company_name(result['raw_content'][url])
            
            # Extract description
            if not result['description'] and url in result['raw_content']:
                result['description'] = self._extract_description(result['raw_content'][url])
            
            logger.info(f"Crawl completed: {len(result['pages_crawled'])} pages, {len(result['emails'])} emails found")
            
        except Exception as e:
            logger.error(f"Error crawling website: {str(e)}")
            result['error'] = str(e)
        
        return result
    
    def _fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch a page and return BeautifulSoup object."""
        try:
            headers = {'User-Agent': self.user_agent}
            response = self.session.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            
            # Only process HTML pages
            content_type = response.headers.get('Content-Type', '')
            if 'text/html' not in content_type:
                return None
            
            return BeautifulSoup(response.text, 'html.parser')
            
        except requests.RequestException as e:
            logger.warning(f"Failed to fetch {url}: {str(e)}")
            return None
    
    def _process_page(
        self,
        soup: BeautifulSoup,
        url: str,
        result: Dict,
        visited_urls: Set[str]
    ):
        """Process a crawled page and extract data."""
        visited_urls.add(url)
        result['pages_crawled'].append(url)
        
        # Get page title and content
        title = soup.find('title')
        title_text = title.get_text().strip() if title else ""
        
        # Get meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_content = meta_desc.get('content', '') if meta_desc else ""
        
        # Get all text content
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()
        
        text_content = soup.get_text(separator=' ', strip=True)
        
        # Store raw content for analysis
        result['raw_content'][url] = {
            'title': title_text,
            'meta_description': meta_content,
            'content': text_content[:5000]  # Limit content length
        }
        
        # Extract emails
        emails = self._extract_emails(soup)
        for email in emails:
            if email not in result['emails']:
                result['emails'].append(email)
        
        # Extract phone numbers
        phones = self._extract_phones(soup)
        for phone in phones:
            if phone not in result['phones']:
                result['phones'].append(phone)
        
        # Extract social links
        social_links = self._extract_social_links(soup)
        for platform, link in social_links.items():
            if platform not in result['social_links']:
                result['social_links'][platform] = link
        
        # Extract products (from product pages)
        if '/product' in url.lower() or '/products' in url.lower():
            products = self._extract_products(soup)
            result['products'].extend(products)
        
        # Extract services
        if '/service' in url.lower() or '/services' in url.lower():
            services = self._extract_services(soup)
            result['services'].extend(services)
        
        # Extract certifications
        certs = self._extract_certifications(soup)
        for cert in certs:
            if cert not in result['certifications']:
                result['certifications'].append(cert)
        
        # Extract countries mentioned
        countries = self._extract_countries(text_content)
        for country in countries:
            if country not in result['countries']:
                result['countries'].append(country)
    
    def _extract_company_name(self, page_content: Dict) -> Optional[str]:
        """Extract company name from page content."""
        # Try title first
        title = page_content.get('title', '')
        if title:
            # Clean up common patterns
            title = re.sub(r'\s*[-|]\s*.*$', '', title)  # Remove after |
            title = re.sub(r'\s*[-_]\s*.*$', '', title)  # Remove after -
            if len(title) > 2 and len(title) < 100:
                return title
        
        # Try h1
        return None
    
    def _extract_description(self, page_content: Dict) -> Optional[str]:
        """Extract description from page content."""
        return page_content.get('meta_description', '')
    
    def _extract_emails(self, soup: BeautifulSoup) -> List[str]:
        """Extract email addresses from page."""
        emails = []
        
        # Find mailto links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('mailto:'):
                email = href.replace('mailto:', '').split('?')[0]
                if self._is_valid_email(email):
                    emails.append(email.lower())
        
        # Find email patterns in text
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        page_text = soup.get_text()
        found_emails = re.findall(email_pattern, page_text)
        
        for email in found_emails:
            if self._is_valid_email(email) and email.lower() not in emails:
                # Filter out common false positives
                if not any(block in email.lower() for block in ['example.com', 'domain.com', 'test.com']):
                    emails.append(email.lower())
        
        return emails
    
    def _is_valid_email(self, email: str) -> bool:
        """Validate email address."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _extract_phones(self, soup: BeautifulSoup) -> List[str]:
        """Extract phone numbers from page."""
        phones = []
        
        # Find tel: links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('tel:'):
                phone = href.replace('tel:', '').strip()
                if phone not in phones:
                    phones.append(phone)
        
        # Find phone patterns in text
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
            r'\d{3}[-.\s]\d{3}[-.\s]\d{4}'
        ]
        
        page_text = soup.get_text()
        for pattern in phone_patterns:
            found = re.findall(pattern, page_text)
            for phone in found:
                # Normalize phone number
                normalized = re.sub(r'[^\d+]', '', phone)
                if len(normalized) >= 10 and len(normalized) <= 15:
                    if phone not in phones:
                        phones.append(phone)
        
        return phones
    
    def _extract_social_links(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract social media links from page."""
        social_links = {}
        
        # Find social media links
        social_patterns = {
            'linkedin': r'linkedin\.com',
            'facebook': r'facebook\.com',
            'instagram': r'instagram\.com',
            'youtube': r'youtube\.com',
            'twitter': r'twitter\.com|x\.com',
            'whatsapp': r'whatsapp\.com'
        }
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            for platform, pattern in social_patterns.items():
                if re.search(pattern, href, re.I):
                    if platform not in social_links:
                        # Clean up the URL
                        clean_url = re.sub(r'\?.*$', '', href)  # Remove query params
                        clean_url = clean_url.rstrip('/')
                        social_links[platform] = clean_url
                    break
        
        return social_links
    
    def _extract_products(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract product information from page."""
        products = []
        
        # Look for product-related elements
        product_selectors = [
            '[class*="product"]',
            '[class*="item"]',
            '[class*="card"]',
            'article',
            '.product-item',
            '.product-card'
        ]
        
        for selector in product_selectors:
            for element in soup.select(selector):
                # Try to extract product name
                name_elem = element.find(['h2', 'h3', 'h4', 'strong', 'a'])
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2 and len(name) < 200:
                        products.append({
                            'name': name,
                            'description': element.get_text(strip=True)[:500]
                        })
        
        return products[:20]  # Limit to 20 products
    
    def _extract_services(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract service information from page."""
        services = []
        
        # Look for service-related elements
        service_selectors = [
            '[class*="service"]',
            '[class*="offering"]',
            'article',
            '.service-item'
        ]
        
        for selector in service_selectors:
            for element in soup.select(selector):
                # Try to extract service name
                name_elem = element.find(['h2', 'h3', 'h4', 'strong'])
                if name_elem:
                    name = name_elem.get_text(strip=True)
                    if name and len(name) > 2 and len(name) < 200:
                        services.append({
                            'name': name,
                            'description': element.get_text(strip=True)[:500]
                        })
        
        return services[:20]  # Limit to 20 services
    
    def _extract_certifications(self, soup: BeautifulSoup) -> List[str]:
        """Extract certification names from page."""
        certifications = []
        
        cert_patterns = [
            r'ISO\s*\d+',
            r'ISO\s*\d+:\d+',
            r'CE\s*Mark',
            r'CE\s*Certified',
            r'UL\s*Listed',
            r'RoHS',
            r'REACH',
            r'GMP',
            r'FDA\s*Registered',
            r'CE',
            r'IATF\s*\d+',
            r'AS9100',
            r'ISO\s*9001',
            r'ISO\s*14001',
            r'OHSAS\s*18001',
            r'ISO\s*45001'
        ]
        
        page_text = soup.get_text()
        for pattern in cert_patterns:
            matches = re.findall(pattern, page_text, re.I)
            for match in matches:
                if match not in certifications:
                    certifications.append(match)
        
        return certifications
    
    def _extract_countries(self, text: str) -> List[str]:
        """Extract country names from text."""
        countries = []
        
        # Common country names to look for
        country_list = [
            'United States', 'USA', 'Canada', 'Mexico', 'United Kingdom', 'UK',
            'Germany', 'France', 'Italy', 'Spain', 'Netherlands', 'Belgium',
            'China', 'India', 'Japan', 'South Korea', 'Taiwan', 'Singapore',
            'Australia', 'New Zealand', 'Brazil', 'Argentina', 'Chile',
            'UAE', 'Saudi Arabia', 'South Africa', 'Egypt', 'Turkey',
            'Poland', 'Czech Republic', 'Hungary', 'Romania', 'Vietnam',
            'Thailand', 'Malaysia', 'Indonesia', 'Philippines'
        ]
        
        text_lower = text.lower()
        for country in country_list:
            if country.lower() in text_lower:
                if country not in countries:
                    countries.append(country)
        
        return countries
    
    def _is_contact_page(self, url: str) -> bool:
        """Check if URL is a contact page."""
        contact_keywords = ['contact', 'reach', 'get-in-touch']
        url_lower = url.lower()
        return any(keyword in url_lower for keyword in contact_keywords)
