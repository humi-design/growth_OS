"""Scraper service that orchestrates the complete scraping workflow."""

from typing import Dict, List, Optional
from datetime import datetime
from flask import current_app
from loguru import logger

from app import db
from app.models import Company, Product, Service, Contact, Certification, Country, SocialLink
from app.services.google_maps import GoogleMapsService
from app.services.web_crawler import WebCrawlerService
from app.services.data_extractor import DataExtractorService

class ScraperService:
    """Service that orchestrates the complete scraping workflow."""
    
    def __init__(self):
        """Initialize the scraper service."""
        self.google_maps_service = GoogleMapsService()
        self.web_crawler_service = None  # Initialized with config
        self.data_extractor_service = DataExtractorService()
    
    def _init_crawler(self):
        """Initialize web crawler with config."""
        if self.web_crawler_service is None:
            self.web_crawler_service = WebCrawlerService(
                timeout=current_app.config.get('CRAWL_TIMEOUT', 30),
                max_retries=current_app.config.get('CRAWL_MAX_RETRIES', 3),
                max_depth=current_app.config.get('CRAWL_MAX_DEPTH', 2),
                user_agent=current_app.config.get('CRAWL_USER_AGENT')
            )
    
    def search_and_import_leads(
        self,
        business_category: str,
        country: str,
        city: str,
        num_leads: int = 20,
        keyword: Optional[str] = None,
        state: Optional[str] = None
    ) -> Dict:
        """
        Search for leads and import them into the database.
        
        Args:
            business_category: Type of business to search for
            country: Country to search in
            city: City to search in
            num_leads: Number of leads to retrieve
            keyword: Optional additional keyword
            state: Optional state/province
            
        Returns:
            Dictionary with search results and import status
        """
        logger.info(f"Searching for leads: {business_category} in {city}, {country}")
        
        try:
            # Search Google Maps
            businesses = self.google_maps_service.search_businesses(
                business_category=business_category,
                country=country,
                city=city,
                num_results=num_leads,
                keyword=keyword,
                state=state
            )
            
            # Import to database
            imported = 0
            companies = []
            
            for business in businesses:
                company = self._import_company(business)
                if company:
                    imported += 1
                    companies.append(company)
            
            logger.info(f"Imported {imported} companies")
            
            return {
                "success": True,
                "total_found": len(businesses),
                "imported": imported,
                "companies": [c.to_dict() for c in companies]
            }
            
        except Exception as e:
            logger.error(f"Error in lead search: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _import_company(self, business_data: Dict) -> Optional[Company]:
        """Import a single company into the database."""
        try:
            # Check if company already exists
            existing = Company.query.filter_by(
                name=business_data.get('name'),
                website=business_data.get('website')
            ).first()
            
            if existing:
                # Update existing company
                existing.phone = business_data.get('phone') or existing.phone
                existing.address = business_data.get('address') or existing.address
                existing.rating = business_data.get('rating') or existing.rating
                existing.reviews_count = business_data.get('reviews_count') or existing.reviews_count
                db.session.commit()
                return existing
            
            # Create new company
            company = Company(
                name=business_data.get('name'),
                google_maps_url=business_data.get('google_maps_url'),
                website=business_data.get('website'),
                phone=business_data.get('phone'),
                address=business_data.get('address'),
                rating=business_data.get('rating'),
                reviews_count=business_data.get('reviews_count'),
                business_category=business_data.get('business_category'),
                country=business_data.get('country'),
                state=business_data.get('state'),
                city=business_data.get('city'),
                status='pending'
            )
            
            db.session.add(company)
            db.session.commit()
            
            return company
            
        except Exception as e:
            logger.error(f"Error importing company: {str(e)}")
            db.session.rollback()
            return None
    
    def crawl_company(self, company_id: int) -> Dict:
        """
        Crawl a company's website and extract data.
        
        Args:
            company_id: Company ID to crawl
            
        Returns:
            Dictionary with crawl results
        """
        logger.info(f"Starting crawl for company ID: {company_id}")
        
        company = Company.query.get(company_id)
        if not company:
            return {"success": False, "error": "Company not found"}
        
        if not company.website:
            return {"success": False, "error": "Company has no website"}
        
        try:
            # Update status
            company.crawl_status = 'in_progress'
            db.session.commit()
            
            # Initialize crawler
            self._init_crawler()
            
            # Crawl website
            crawl_result = self.web_crawler_service.crawl_website(company.website)
            
            # Process and save extracted data
            self._process_crawl_result(company, crawl_result)
            
            # Update company status
            company.crawl_status = 'completed'
            company.crawled_at = datetime.utcnow()
            company.status = 'crawled'
            db.session.commit()
            
            logger.info(f"Crawl completed for company: {company.name}")
            
            return {
                "success": True,
                "company_id": company_id,
                "pages_crawled": len(crawl_result.get('pages_crawled', [])),
                "emails_found": len(crawl_result.get('emails', [])),
                "products_found": len(crawl_result.get('products', [])),
                "services_found": len(crawl_result.get('services', []))
            }
            
        except Exception as e:
            logger.error(f"Error crawling company: {str(e)}")
            company.crawl_status = 'failed'
            company.crawl_error = str(e)
            db.session.commit()
            
            return {
                "success": False,
                "error": str(e)
            }
    
    def _process_crawl_result(self, company: Company, crawl_result: Dict):
        """Process and save crawl result to database."""
        # Extract structured data
        extracted_data = self.data_extractor_service.extract_company_data(
            crawl_result,
            base_data={
                'name': company.name,
                'website': company.website,
                'phone': company.phone,
                'address': company.address
            }
        )
        
        # Update company description
        if extracted_data.get('description') and not company.description:
            company.description = extracted_data['description']
        
        # Update contact page
        if extracted_data.get('contact_page') and not company.contact_page:
            company.contact_page = extracted_data['contact_page']
        
        # Process emails
        for email in extracted_data.get('emails', []):
            existing = Contact.query.filter_by(company_id=company.id, email=email).first()
            if not existing:
                contact = Contact(
                    company_id=company.id,
                    email=email,
                    email_source='website',
                    is_primary=(Contact.query.filter_by(company_id=company.id).count() == 0)
                )
                db.session.add(contact)
        
        # Process products
        for product_data in extracted_data.get('products', []):
            product = Product(
                company_id=company.id,
                name=product_data.get('name'),
                category=product_data.get('category'),
                material=product_data.get('material'),
                industry=product_data.get('industry'),
                applications=product_data.get('applications'),
                description=product_data.get('description')
            )
            db.session.add(product)
        
        # Process services
        for service_data in extracted_data.get('services', []):
            service = Service(
                company_id=company.id,
                name=service_data.get('name'),
                category=service_data.get('category'),
                description=service_data.get('description')
            )
            db.session.add(service)
        
        # Process certifications
        for cert_name in extracted_data.get('certifications', []):
            cert = Certification(
                company_id=company.id,
                name=cert_name,
                type=self._extract_cert_type(cert_name)
            )
            db.session.add(cert)
        
        # Process countries
        for country_name in extracted_data.get('countries_served', []):
            country = Country(
                company_id=company.id,
                name=country_name,
                type='served'
            )
            db.session.add(country)
        
        # Process social links
        for platform, url in extracted_data.get('social_links', {}).items():
            # Map platform to company field
            platform_field = {
                'linkedin': 'linkedin_url',
                'facebook': 'facebook_url',
                'instagram': 'instagram_url',
                'youtube': 'youtube_url',
                'whatsapp': 'whatsapp'
            }.get(platform)
            
            if platform_field:
                setattr(company, platform_field, url)
            else:
                # Store in social_links table
                social_link = SocialLink(
                    company_id=company.id,
                    platform=platform,
                    url=url
                )
                db.session.add(social_link)
        
        # Update phone if we found one
        if extracted_data.get('phones') and not company.phone:
            company.phone = extracted_data['phones'][0]
        
        db.session.commit()
    
    def _extract_cert_type(self, cert_name: str) -> str:
        """Extract certification type from name."""
        cert_name_lower = cert_name.lower()
        
        if 'iso' in cert_name_lower:
            return 'ISO'
        elif 'ce' in cert_name_lower:
            return 'CE'
        elif 'ul' in cert_name_lower:
            return 'UL'
        elif 'fda' in cert_name_lower:
            return 'FDA'
        elif 'rohs' in cert_name_lower:
            return 'RoHS'
        elif 'reach' in cert_name_lower:
            return 'REACH'
        elif 'gmp' in cert_name_lower:
            return 'GMP'
        elif 'iatf' in cert_name_lower:
            return 'IATF'
        elif 'as9100' in cert_name_lower:
            return 'AS9100'
        else:
            return 'Other'
    
    def get_company_with_relations(self, company_id: int) -> Optional[Dict]:
        """Get company with all related data."""
        company = Company.query.get(company_id)
        if not company:
            return None
        
        return company.to_dict(include_relations=True)
