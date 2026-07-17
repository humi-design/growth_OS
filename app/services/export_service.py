"""Export service for generating CSV and Excel exports."""

import csv
import io
from typing import List, Dict, Optional
from datetime import datetime
from loguru import logger

class ExportService:
    """Service for exporting data to CSV and Excel formats."""
    
    def export_companies_to_csv(self, companies: List[Dict]) -> bytes:
        """
        Export companies to CSV format.
        
        Args:
            companies: List of company dictionaries
            
        Returns:
            CSV file bytes
        """
        logger.info(f"Exporting {len(companies)} companies to CSV")
        
        if not companies:
            return b""
        
        # Define columns to export
        columns = [
            'id', 'name', 'website', 'phone', 'address', 'rating', 'reviews_count',
            'business_category', 'country', 'state', 'city', 'description',
            'email', 'status', 'created_at'
        ]
        
        # Flatten companies for export
        rows = []
        for company in companies:
            row = {
                'id': company.get('id'),
                'name': company.get('name'),
                'website': company.get('website'),
                'phone': company.get('phone'),
                'address': company.get('address'),
                'rating': company.get('rating'),
                'reviews_count': company.get('reviews_count'),
                'business_category': company.get('business_category'),
                'country': company.get('country'),
                'state': company.get('state'),
                'city': company.get('city'),
                'description': company.get('description', '')[:500] if company.get('description') else '',
                'email': self._get_primary_email(company),
                'status': company.get('status'),
                'created_at': company.get('created_at')
            }
            rows.append(row)
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
        
        return output.getvalue().encode('utf-8')
    
    def export_companies_to_excel(self, companies: List[Dict]) -> bytes:
        """
        Export companies to Excel format.
        
        Args:
            companies: List of company dictionaries
            
        Returns:
            Excel file bytes
        """
        logger.info(f"Exporting {len(companies)} companies to Excel")
        
        if not companies:
            return b""
        
        # Prepare data for multiple sheets
        # Sheet 1: Companies
        company_data = []
        for company in companies:
            company_data.append({
                'ID': company.get('id'),
                'Name': company.get('name'),
                'Website': company.get('website'),
                'Phone': company.get('phone'),
                'Address': company.get('address'),
                'Rating': company.get('rating'),
                'Reviews Count': company.get('reviews_count'),
                'Category': company.get('business_category'),
                'Country': company.get('country'),
                'State': company.get('state'),
                'City': company.get('city'),
                'Description': company.get('description', '')[:1000] if company.get('description') else '',
                'Status': company.get('status'),
                'Created At': company.get('created_at')
            })
        
        # Sheet 2: Products
        product_data = []
        for company in companies:
            for product in company.get('products', []):
                product_data.append({
                    'Company ID': company.get('id'),
                    'Company Name': company.get('name'),
                    'Product Name': product.get('name'),
                    'Category': product.get('category'),
                    'Material': product.get('material'),
                    'Industry': product.get('industry'),
                    'Applications': product.get('applications'),
                    'DIN Standard': product.get('din_standard'),
                    'ISO Standard': product.get('iso_standard'),
                    'ASTM Standard': product.get('astm_standard'),
                    'HS Code': product.get('hs_code'),
                    'Export Ready': product.get('export_readiness'),
                    'OEM Available': product.get('oem_available'),
                    'MOQ': product.get('moq')
                })
        
        # Sheet 3: Services
        service_data = []
        for company in companies:
            for service in company.get('services', []):
                service_data.append({
                    'Company ID': company.get('id'),
                    'Company Name': company.get('name'),
                    'Service Name': service.get('name'),
                    'Category': service.get('category'),
                    'Description': service.get('description', '')[:500] if service.get('description') else ''
                })
        
        # Sheet 4: AI Analysis
        analysis_data = []
        for company in companies:
            for analysis in company.get('ai_analysis', []):
                analysis_data.append({
                    'Company ID': company.get('id'),
                    'Company Name': company.get('name'),
                    'Analysis Type': analysis.get('analysis_type'),
                    'Summary': analysis.get('summary', '')[:1000] if analysis.get('summary') else '',
                    'Confidence': analysis.get('confidence_score'),
                    'Created At': analysis.get('created_at')
                })
        
        # Create Excel file without pandas
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        
        wb = Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Companies sheet
        if company_data:
            ws = wb.create_sheet('Companies')
            headers = list(company_data[0].keys()) if company_data else []
            ws.append(headers)
            for row in company_data:
                ws.append(list(row.values()))
        
        # Products sheet
        if product_data:
            ws = wb.create_sheet('Products')
            headers = list(product_data[0].keys()) if product_data else []
            ws.append(headers)
            for row in product_data:
                ws.append(list(row.values()))
        
        # Services sheet
        if service_data:
            ws = wb.create_sheet('Services')
            headers = list(service_data[0].keys()) if service_data else []
            ws.append(headers)
            for row in service_data:
                ws.append(list(row.values()))
        
        # AI Analysis sheet
        if analysis_data:
            ws = wb.create_sheet('AI Analysis')
            headers = list(analysis_data[0].keys()) if analysis_data else []
            ws.append(headers)
            for row in analysis_data:
                ws.append(list(row.values()))
        
        output = io.BytesIO()
        wb.save(output)
        
        return output.getvalue()
    
    def export_company_detail_to_excel(self, company: Dict) -> bytes:
        """
        Export a single company's complete details to Excel.
        
        Args:
            company: Company dictionary with all related data
            
        Returns:
            Excel file bytes
        """
        logger.info(f"Exporting detailed report for company: {company.get('name')}")
        
        from openpyxl import Workbook
        
        wb = Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Company Info sheet
        ws = wb.create_sheet('Company Info')
        fields = ['Name', 'Website', 'Phone', 'Address', 'Rating', 'Reviews',
                 'Category', 'Country', 'State', 'City', 'Description',
                 'Status', 'LinkedIn', 'Facebook', 'Instagram', 'WhatsApp']
        values = [
            company.get('name'),
            company.get('website'),
            company.get('phone'),
            company.get('address'),
            company.get('rating'),
            company.get('reviews_count'),
            company.get('business_category'),
            company.get('country'),
            company.get('state'),
            company.get('city'),
            company.get('description', '')[:2000] if company.get('description') else '',
            company.get('status'),
            company.get('linkedin_url'),
            company.get('facebook_url'),
            company.get('instagram_url'),
            company.get('whatsapp')
        ]
        for i, (f, v) in enumerate(zip(fields, values), 1):
            ws.cell(row=i, column=1, value=f)
            ws.cell(row=i, column=2, value=v)
        
        # Products sheet
        products = company.get('products', [])
        if products:
            ws = wb.create_sheet('Products')
            headers = ['Name', 'Category', 'Material', 'Industry', 'Applications',
                      'DIN Standard', 'ISO Standard', 'ASTM Standard', 'HS Code',
                      'Export Ready', 'OEM Available', 'MOQ']
            ws.append(headers)
            for p in products:
                ws.append([
                    p.get('name'),
                    p.get('category'),
                    p.get('material'),
                    p.get('industry'),
                    p.get('applications'),
                    p.get('din_standard'),
                    p.get('iso_standard'),
                    p.get('astm_standard'),
                    p.get('hs_code'),
                    'Yes' if p.get('export_readiness') else 'No',
                    'Yes' if p.get('oem_available') else 'No',
                    p.get('moq')
                ])
        
        # Services sheet
        services = company.get('services', [])
        if services:
            ws = wb.create_sheet('Services')
            ws.append(['Name', 'Category', 'Description'])
            for s in services:
                ws.append([s.get('name'), s.get('category'), s.get('description', '')[:500]])
        
        # Contacts sheet
        contacts = company.get('contacts', [])
        if contacts:
            ws = wb.create_sheet('Contacts')
            ws.append(['Email', 'Source', 'Primary'])
            for c in contacts:
                ws.append([c.get('email'), c.get('email_source'),
                          'Yes' if c.get('is_primary') else 'No'])
        
        # Emails sheet
        emails = company.get('emails', [])
        if emails:
            ws = wb.create_sheet('Emails')
            ws.append(['Type', 'Subject', 'Status', 'Sent At'])
            for e in emails:
                ws.append([e.get('email_type'), e.get('subject'),
                          e.get('status'), e.get('sent_at')])
        
        output = io.BytesIO()
        wb.save(output)
        
        return output.getvalue()
    
    def export_to_csv_bytes(self, data: List[Dict], filename: str) -> tuple:
        """
        Export data to CSV with proper headers.
        
        Args:
            data: List of dictionaries to export
            filename: Filename for the download
            
        Returns:
            Tuple of (bytes, content_type, filename)
        """
        output = io.StringIO()
        
        if not data:
            return b"", 'text/csv', filename
        
        # Get all unique keys from all dictionaries
        fieldnames = list(data[0].keys())
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
        
        return output.getvalue().encode('utf-8'), 'text/csv', filename
    
    def _get_primary_email(self, company: Dict) -> Optional[str]:
        """Get primary email from company data."""
        contacts = company.get('contacts', [])
        for contact in contacts:
            if contact.get('is_primary'):
                return contact.get('email')
        if contacts:
            return contacts[0].get('email')
        return None
