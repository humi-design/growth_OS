"""AI service for interacting with Ollama and Qwen 3."""

import json
import re
from typing import Dict, Optional, Any
import requests
from loguru import logger

class AIService:
    """Service for AI analysis using Ollama with Qwen 3."""
    
    def __init__(self, ollama_url: str = "http://localhost:11434", model: str = "qwen3"):
        """Initialize the AI service."""
        self.ollama_url = ollama_url.rstrip('/')
        self.model = model
        self.api_endpoint = f"{self.ollama_url}/api/generate"
        
    def check_connection(self) -> bool:
        """Check if Ollama is accessible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama connection check failed: {str(e)}")
            return False
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, json_mode: bool = False) -> str:
        """
        Generate text using Ollama.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            json_mode: Whether to request JSON output
            
        Returns:
            Generated text response
        """
        logger.info(f"Generating response with model {self.model}")
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Prepare request payload
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        
        if json_mode:
            payload["format"] = "json"
        
        try:
            response = requests.post(self.api_endpoint, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
            
        except requests.RequestException as e:
            logger.error(f"Error calling Ollama: {str(e)}")
            raise
    
    def analyze_company(self, company_data: Dict) -> Dict:
        """
        Perform company analysis using AI.
        
        Args:
            company_data: Company data dictionary
            
        Returns:
            Analysis results dictionary
        """
        logger.info(f"Analyzing company: {company_data.get('name', 'Unknown')}")
        
        prompt = f"""Analyze the following company and provide a structured analysis.

Company Name: {company_data.get('name', 'Not specified')}
Website: {company_data.get('website', 'Not specified')}
Business Category: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')}

Products: {json.dumps(company_data.get('products', [])[:10], indent=2)}
Services: {json.dumps(company_data.get('services', [])[:10], indent=2)}

INSTRUCTIONS:
1. Extract FACTS only from the provided information above
2. Clearly label any INFERENCE with "INFERENCE:" prefix
3. If information is not available, use "Not specified" or "Unknown"
4. Provide your response in valid JSON format

Return JSON with these fields:
- industry: The primary industry
- business_model: B2B, B2C, B2B/B2C
- company_type: Manufacturer, Distributor, Service Provider, etc.
- target_customers: Who are their typical customers
- markets_served: List of markets/regions
- strengths: List of company strengths (facts from data)
- weaknesses: List of potential weaknesses (inferences)
- technology_used: Technologies mentioned
- website_quality: good, average, or poor
- contact_methods: Available contact methods
- growth_indicators: Signs of growth or stability
- digital_presence: Assessment of online presence"""

        system_prompt = """You are an expert business analyst. Analyze companies based ONLY on the provided data.
Never invent facts. Clearly distinguish between facts (from provided data) and inferences (your analysis).
Always return valid JSON."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            # Parse JSON from response
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error analyzing company: {str(e)}")
            return {"error": str(e)}
    
    def analyze_products(self, company_data: Dict) -> Dict:
        """
        Analyze company products using AI.
        
        Args:
            company_data: Company data dictionary
            
        Returns:
            Product analysis results
        """
        logger.info(f"Analyzing products for company: {company_data.get('name', 'Unknown')}")
        
        products = company_data.get('products', [])
        if not products:
            return {"products": [], "note": "No products found to analyze"}
        
        products_text = "\n".join([
            f"- {p.get('name', 'Unknown')}: {p.get('description', 'No description')[:200]}"
            for p in products[:20]
        ])
        
        prompt = f"""Analyze the following products and provide detailed information for each.

Products:
{products_text}

Company: {company_data.get('name', 'Unknown')}
Industry: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')[:500]}

INSTRUCTIONS:
1. Analyze each product based on the provided information
2. For each product, extract or infer:
   - Product Name (use the provided name)
   - Category (classify the product type)
   - Material (if mentioned or inferrable)
   - Industry (primary industry served)
   - Applications (likely uses)
   - Manufacturing Process (if inferrable)
   - DIN Standard (if applicable, otherwise null)
   - ISO Standard (if applicable, otherwise null)
   - ASTM Standard (if applicable, otherwise null)
   - HS Code (estimated 6-10 digit code for international trade)
   - Product Description (from provided data)
   - Export Readiness (true/false based on available info)
   - OEM Available (true/false if mentioned)
   - MOQ (minimum order quantity if mentioned)

Return valid JSON in this format:
{{"products": [{{"product_name": "", "category": "", "material": "", "industry": "", "applications": "", "manufacturing_process": "", "din_standard": "", "iso_standard": "", "astm_standard": "", "hs_code": "", "product_description": "", "export_readiness": true/false, "oem_available": true/false, "moq": ""}}]}}"""

        system_prompt = """You are an expert product analyst specializing in international trade and manufacturing.
Analyze products based ONLY on the provided data. Never invent specifications.
Always return valid JSON."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error analyzing products: {str(e)}")
            return {"products": [], "error": str(e)}
    
    def generate_export_intelligence(self, company_data: Dict) -> Dict:
        """
        Generate export and import intelligence using AI.
        
        Args:
            company_data: Company data dictionary
            
        Returns:
            Export/Import intelligence results
        """
        logger.info(f"Generating export intelligence for: {company_data.get('name', 'Unknown')}")
        
        prompt = f"""Generate export and import intelligence for the following company.

Company: {company_data.get('name', 'Unknown')}
Website: {company_data.get('website', 'Not specified')}
Industry: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')[:500]}

Products: {json.dumps(company_data.get('products', [])[:15], indent=2)}
Services: {json.dumps(company_data.get('services', [])[:10], indent=2)}
Certifications: {json.dumps(company_data.get('certifications', []))}
Countries Mentioned: {json.dumps(company_data.get('countries_served', []))}

INSTRUCTIONS:
1. Base your analysis ONLY on the provided data
2. Mark INFERENCE: for any inferred information
3. Never fabricate financial data
4. For margin estimation, classify as Low, Medium, High, or Very High with reasoning
5. Return valid JSON

Return JSON with these fields:
- products_manufactured: List of products they likely manufacture
- products_exported: Products they likely export
- products_likely_imported: Products they might need to import
- industries_served: Industries they serve
- countries_mentioned: Countries mentioned in their data
- possible_export_markets: Potential export destinations
- potential_import_markets: Potential import sources
- suggested_new_markets: New market suggestions
- manufacturing_strengths: Manufacturing advantages
- certifications: Certifications they have
- packaging_types: Likely packaging approaches
- oem_capability: true/false
- private_label_capability: true/false
- production_capacity: Estimated capacity (or "Not specified")
- factory_type: Type of manufacturing facility
- trade_opportunities: Potential trade opportunities
- buyer_personas: Ideal buyer profiles
- suggested_distributors: Types of distributors to target
- suggested_importers: Types of importers to target
- suggested_exporters: Types of exporters to approach
- suggested_industries: Industries to target
- competitive_advantages: What makes them competitive
- potential_risks: Potential business risks
- important_notes: Key considerations
- margin_estimation: {{"category": "Low/Medium/High/Very High", "confidence": "Low/Medium/High", "reasoning": "explanation"}}

Example margin response: "Estimated medium margin because the company manufactures customized industrial components rather than commodity products. This is an inference based on the product mix and not on financial statements.\""""

        system_prompt = """You are an expert international trade consultant. Provide trade intelligence based ONLY on available data.
Never invent facts. Clearly mark inferences. Never provide false financial data.
Always return valid JSON."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error generating intelligence: {str(e)}")
            return {"error": str(e)}
    
    def generate_sales_opportunities(self, company_data: Dict) -> Dict:
        """
        Generate AI sales opportunity suggestions.
        
        Args:
            company_data: Company data dictionary
            
        Returns:
            Sales opportunity suggestions
        """
        logger.info(f"Generating sales opportunities for: {company_data.get('name', 'Unknown')}")
        
        prompt = f"""Analyze this company and suggest AI-powered sales automation opportunities.

Company: {company_data.get('name', 'Unknown')}
Industry: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')[:500]}
Products: {[p.get('name', '') for p in company_data.get('products', [])[:10]]}
Services: {[s.get('name', '') for s in company_data.get('services', [])[:10]]}

Suggest AI automation opportunities from this list (rank each 1-5 stars):
- AI Chatbot
- Lead Qualification
- CRM Automation
- Quotation Automation
- RFQ Automation
- ERP Integration
- Inventory Forecasting
- WhatsApp Automation
- Customer Support AI
- Document Automation
- Sales Automation

Return valid JSON:
{{"opportunities": [
  {{"opportunity": "Name", "rank": 5, "rank_display": "★★★★★", "reason": "Why this fits"}},
  ...]}}"""

        system_prompt = """You are an AI sales consultant. Recommend automation opportunities based on company profile.
Return valid JSON only."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error generating opportunities: {str(e)}")
            return {"opportunities": [], "error": str(e)}
    
    def generate_competitor_analysis(self, company_data: Dict) -> Dict:
        """
        Generate competitor analysis using AI.
        
        Args:
            company_data: Company data dictionary
            
        Returns:
            Competitor analysis results
        """
        logger.info(f"Generating competitor analysis for: {company_data.get('name', 'Unknown')}")
        
        prompt = f"""Analyze this company and suggest likely competitors.

Company: {company_data.get('name', 'Unknown')}
Industry: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')[:500]}
Products: {[p.get('name', '') for p in company_data.get('products', [])[:10]]}
Services: {[s.get('name', '') for s in company_data.get('services', [])[:10]]}
Website Quality: {company_data.get('website_quality', 'Not analyzed')}

INSTRUCTIONS:
1. Suggest 5-10 likely competitors based on the company profile
2. Analyze their positioning relative to this company
3. Identify market segment
4. Compare products, digital presence, and strengths/weaknesses

Return valid JSON:
{{"likely_competitors": ["Competitor names..."],
"business_positioning": "Their market position",
"market_segment": "The segment they serve",
"product_comparison": ["Comparison points..."],
"digital_comparison": ["Digital presence comparison..."],
"strength_comparison": ["Strength comparison..."],
"weakness_comparison": ["Weakness comparison..."]}}"""

        system_prompt = """You are a competitive intelligence analyst. Identify competitors and analyze market positioning.
Return valid JSON only."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error generating competitor analysis: {str(e)}")
            return {"error": str(e)}
    
    def generate_personalized_email(self, company_data: Dict, observation: str = None) -> Dict:
        """
        Generate a personalized outreach email.
        
        Args:
            company_data: Company data dictionary
            observation: Specific website observation to mention
            
        Returns:
            Email content dictionary
        """
        logger.info(f"Generating personalized email for: {company_data.get('name', 'Unknown')}")
        
        # Get a random or specific observation from website content
        if not observation:
            # Try to extract an observation from the data
            observation = self._extract_website_observation(company_data)
        
        prompt = f"""Generate a personalized B2B outreach email for this company.

Company: {company_data.get('name', 'Unknown')}
Industry: {company_data.get('business_category', 'Not specified')}
Products/Services: {[p.get('name', '') for p in (company_data.get('products', []) + company_data.get('services', []))[:5]]}

Website Observation: {observation}

RULES (CRITICAL):
- Mention exactly ONE specific observation from the website
- NEVER invent facts not present in the observation
- Maximum 120 words total
- End with exactly ONE simple question
- Professional but personal tone
- NO clichés like "I hope this email finds you well"
- NO generic statements like "I came across your company"
- Be specific and relevant

Return valid JSON:
{{"subject": "Email subject line (max 60 chars)",
"hook": "One sentence that grabs attention (mention the observation)",
"body": "Email body (max 120 words)"}}"""

        system_prompt = """You are an expert B2B sales copywriter. Write compelling, personalized emails.
Never invent facts. Follow all rules strictly. Return valid JSON only."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error generating email: {str(e)}")
            return {"error": str(e)}
    
    def generate_followup_emails(self, company_data: Dict, initial_email: str = None) -> Dict:
        """
        Generate follow-up emails.
        
        Args:
            company_data: Company data dictionary
            initial_email: The initial outreach email
            
        Returns:
            Dictionary with 3 follow-up emails
        """
        logger.info(f"Generating follow-up emails for: {company_data.get('name', 'Unknown')}")
        
        prompt = f"""Generate 3 follow-up emails for a B2B outreach sequence.

Company: {company_data.get('name', 'Unknown')}
Initial Email: {initial_email or 'Previous email not available'}

RULES:
- Follow-up 1: Sent 3-5 days after initial email, gentle reminder
- Follow-up 2: Sent 7-10 days after, different angle or new value
- Follow-up 3: Sent 14-21 days after, final attempt with different approach
- Each email max 80 words
- End each with a simple question or call-to-action
- Professional tone
- Vary the approach in each email

Return valid JSON:
{{"followup_1": {{"subject": "", "body": ""}},
"followup_2": {{"subject": "", "body": ""}},
"followup_3": {{"subject": "", "body": ""}}}}"""

        system_prompt = """You are a B2B sales specialist. Write effective follow-up sequences.
Return valid JSON only."""

        try:
            response = self.generate(prompt, system_prompt, json_mode=True)
            return self._parse_json_response(response)
        except Exception as e:
            logger.error(f"Error generating follow-ups: {str(e)}")
            return {"error": str(e)}
    
    def custom_prompt(self, company_data: Dict, custom_question: str) -> str:
        """
        Process a custom prompt/question about the company.
        
        Args:
            company_data: Company data dictionary
            custom_question: User's custom question/prompt
            
        Returns:
            AI response text
        """
        logger.info(f"Processing custom prompt for: {company_data.get('name', 'Unknown')}")
        
        # Build context from company data
        context = f"""Company Information:
Name: {company_data.get('name', 'Not specified')}
Website: {company_data.get('website', 'Not specified')}
Industry: {company_data.get('business_category', 'Not specified')}
Description: {company_data.get('description', 'Not specified')[:1000]}

Products:
{json.dumps(company_data.get('products', [])[:10], indent=2)}

Services:
{json.dumps(company_data.get('services', [])[:10], indent=2)}

Certifications: {', '.join(company_data.get('certifications', []) or ['Not specified'])}
Countries Served: {', '.join(company_data.get('countries_served', []) or ['Not specified'])}

---
USER QUESTION/PROMPT:
{custom_question}

---
INSTRUCTIONS:
Answer the user's question based ONLY on the provided company data.
If the question cannot be answered from the data, say so clearly.
Distinguish between facts (from data) and inferences (your analysis).
Provide clear, professional responses."""

        system_prompt = """You are a helpful business analyst assistant. Answer questions based on provided data.
Never invent facts. Be clear and professional."""

        try:
            return self.generate(context, system_prompt)
        except Exception as e:
            logger.error(f"Error processing custom prompt: {str(e)}")
            return f"Error processing request: {str(e)}"
    
    def _extract_website_observation(self, company_data: Dict) -> str:
        """Extract a specific observation from company data for email personalization."""
        observations = []
        
        # From description
        desc = company_data.get('description', '')
        if desc:
            # Take first meaningful sentence
            sentences = re.split(r'[.!?]', desc)
            for s in sentences:
                if len(s.strip()) > 30:
                    observations.append(f"They describe themselves: '{s.strip()[:150]}'")
                    break
        
        # From products
        products = company_data.get('products', [])
        if products:
            product_names = [p.get('name', '') for p in products[:3] if p.get('name')]
            if product_names:
                observations.append(f"They offer products like: {', '.join(product_names)}")
        
        # From services
        services = company_data.get('services', [])
        if services:
            service_names = [s.get('name', '') for s in services[:3] if s.get('name')]
            if service_names:
                observations.append(f"Their services include: {', '.join(service_names)}")
        
        # From certifications
        certs = company_data.get('certifications', [])
        if certs:
            observations.append(f"They hold certifications: {', '.join(certs[:3])}")
        
        # From countries
        countries = company_data.get('countries_served', [])
        if countries:
            observations.append(f"They serve markets in: {', '.join(countries[:5])}")
        
        # Return random observation or default
        if observations:
            import random
            return random.choice(observations)
        
        return "I noticed your professional website and strong online presence."
    
    def _parse_json_response(self, response: str) -> Dict:
        """Parse JSON from AI response, handling various formats."""
        # Try direct JSON parse first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from markdown code blocks
        json_patterns = [
            r'```json\s*(.*?)\s*```',
            r'```\s*(.*?)\s*```',
            r'(\{.*\})',
            r'(\[.*\])'
        ]
        
        for pattern in json_patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(1))
                except json.JSONDecodeError:
                    continue
        
        # Return error if no valid JSON found
        logger.warning(f"Could not parse JSON from response: {response[:200]}")
        return {"error": "Could not parse response", "raw_response": response[:500]}
