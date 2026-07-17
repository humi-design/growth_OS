# B2B Lead Generation & Business Intelligence Platform - MVP Specification

## 1. Project Overview

**Project Name:** GrowthOS - AI-Powered B2B Lead Generation Platform

**Core Functionality:** A production-ready web application that helps users find businesses from Google Maps, scrape their websites, analyze them using AI (Qwen 3 via Ollama), generate personalized outreach emails, and provide comprehensive business intelligence for manufacturers, exporters, importers, and service companies.

**Target Users:** 
- Manufacturers looking for export opportunities
- Exporters seeking new markets
- Importers finding suppliers
- Service companies targeting B2B clients

---

## 2. Technology Stack

| Component | Technology | Version |
|-----------|-------------|---------|
| Backend | Flask | 3.0+ |
| Language | Python | 3.9+ |
| Frontend | Bootstrap 5 | 5.3+ |
| Templates | Jinja2 | (included with Flask) |
| Database | MySQL | 8.0+ |
| ORM | SQLAlchemy | 2.0+ |
| AI | Ollama + Qwen 3 | Latest |
| Web Crawling | Crawl4AI + BeautifulSoup4 | Latest |
| Email | SMTP (built-in) | - |
| Logging | Loguru | Latest |
| Environment | python-dotenv | Latest |
| Export | pandas, openpyxl | Latest |

---

## 3. Project Structure

```
growth_OS/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration loader
│   ├── extensions.py            # Flask extensions
│   ├── models/                  # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── company.py
│   │   ├── contact.py
│   │   ├── product.py
│   │   ├── service.py
│   │   ├── certification.py
│   │   ├── country.py
│   │   ├── social_link.py
│   │   ├── ai_analysis.py
│   │   ├── email.py
│   │   ├── custom_prompt.py
│   │   └── api_config.py        # For admin API management
│   ├── services/                # Business logic
│   │   ├── __init__.py
│   │   ├── google_maps.py       # Google Maps scraping
│   │   ├── web_crawler.py       # Website crawling
│   │   ├── data_extractor.py    # Data extraction from websites
│   │   ├── ai_service.py        # Qwen 3 AI integration
│   │   ├── email_service.py     # Email generation & sending
│   │   ├── export_service.py    # CSV/Excel export
│   │   └── scraper_service.py   # Orchestrates the scraping workflow
│   ├── api/                     # API routes
│   │   ├── __init__.py
│   │   ├── companies.py
│   │   ├── leads.py
│   │   ├── ai.py
│   │   ├── emails.py
│   │   ├── export.py
│   │   └── admin.py            # Admin panel API configuration
│   ├── templates/               # Jinja2 templates
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── leads/
│   │   │   ├── search.html
│   │   │   └── results.html
│   │   ├── companies/
│   │   │   ├── list.html
│   │   │   └── detail.html
│   │   ├── ai/
│   │   │   ├── analysis.html
│   │   │   ├── email_generator.html
│   │   │   ├── intelligence.html
│   │   │   └── custom_prompt.html
│   │   ├── export/
│   │   │   └── index.html
│   │   ├── settings/
│   │   │   ├── index.html
│   │   │   └── api_config.html  # Admin API management
│   │   └── auth/
│   │       └── login.html
│   ├── static/
│   │   ├── css/
│   │   │   └── custom.css
│   │   ├── js/
│   │   │   └── main.js
│   │   └── img/
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── validators.py
│   │   ├── formatters.py
│   │   └── helpers.py
│   └── errors/
│       ├── handlers.py
│       └── exceptions.py
├── migrations/                   # Database migrations (if using Flask-Migrate)
├── tests/                        # Unit tests
├── .env                          # Environment variables
├── .env.example                  # Example environment file
├── requirements.txt             # Python dependencies
├── run.py                        # Application entry point
├── config.yaml                   # Application configuration
└── SPEC.md                       # This specification

---

## 4. Database Schema

### 4.1 companies
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| name | VARCHAR(500) | Company name |
| google_maps_url | VARCHAR(1000) | Google Maps listing URL |
| website | VARCHAR(1000) | Company website |
| phone | VARCHAR(100) | Phone number |
| address | VARCHAR(1000) | Physical address |
| rating | DECIMAL(2,1) | Google rating (0-5) |
| reviews_count | INT | Number of reviews |
| business_category | VARCHAR(500) | Business type |
| country | VARCHAR(100) | Country |
| state | VARCHAR(100) | State/Province |
| city | VARCHAR(100) | City |
| description | TEXT | Business description |
| contact_page | VARCHAR(1000) | Contact page URL |
| linkedin_url | VARCHAR(1000) | LinkedIn profile |
| facebook_url | VARCHAR(1000) | Facebook page |
| instagram_url | VARCHAR(1000) | Instagram page |
| youtube_url | VARCHAR(1000) | YouTube channel |
| whatsapp | VARCHAR(100) | WhatsApp number |
| status | ENUM | 'pending', 'crawled', 'analyzed', 'emailed' |
| crawl_status | VARCHAR(50) | Current crawl status |
| crawl_error | TEXT | Error message if crawl failed |
| created_at | DATETIME | Creation timestamp |
| updated_at | DATETIME | Last update timestamp |

### 4.2 products
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| name | VARCHAR(500) | Product name |
| category | VARCHAR(255) | Product category |
| material | VARCHAR(255) | Material used |
| industry | VARCHAR(255) | Industry served |
| applications | TEXT | Product applications |
| manufacturing_process | VARCHAR(500) | Manufacturing process |
| din_standard | VARCHAR(100) | DIN standard (if applicable) |
| iso_standard | VARCHAR(100) | ISO standard (if applicable) |
| astm_standard | VARCHAR(100) | ASTM standard (if applicable) |
| hs_code | VARCHAR(50) | HS code (estimated) |
| description | TEXT | Product description |
| export_readiness | BOOLEAN | Export ready status |
| oem_available | BOOLEAN | OEM availability |
| moq | VARCHAR(100) | Minimum order quantity |
| created_at | DATETIME | Creation timestamp |

### 4.3 services
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| name | VARCHAR(500) | Service name |
| category | VARCHAR(255) | Service category |
| description | TEXT | Service description |
| created_at | DATETIME | Creation timestamp |

### 4.4 contacts
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| email | VARCHAR(255) | Contact email |
| email_source | VARCHAR(50) | 'website', 'ai_inferred', 'manual' |
| is_primary | BOOLEAN | Primary contact flag |
| created_at | DATETIME | Creation timestamp |

### 4.5 certifications
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| name | VARCHAR(255) | Certification name |
| type | VARCHAR(100) | Certification type (ISO, CE, etc.) |
| issued_date | DATE | Issue date |
| expiry_date | DATE | Expiry date |
| created_at | DATETIME | Creation timestamp |

### 4.6 countries
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| name | VARCHAR(100) | Country name |
| type | ENUM | 'served', 'exported', 'imported' |
| created_at | DATETIME | Creation timestamp |

### 4.7 social_links
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| platform | VARCHAR(50) | Platform name |
| url | VARCHAR(1000) | Profile URL |
| created_at | DATETIME | Creation timestamp |

### 4.8 ai_analysis
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| analysis_type | VARCHAR(50) | Type of analysis |
| analysis_data | JSON | Analysis results as JSON |
| summary | TEXT | Human-readable summary |
| confidence_score | DECIMAL(3,2) | AI confidence (0-1) |
| created_at | DATETIME | Creation timestamp |

### 4.9 emails
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| email_type | VARCHAR(50) | 'outreach', 'followup_1', 'followup_2', 'followup_3' |
| subject | VARCHAR(500) | Email subject |
| body | TEXT | Email body |
| status | ENUM | 'draft', 'sent', 'failed' |
| sent_at | DATETIME | Sent timestamp |
| sent_via | VARCHAR(50) | SMTP or other |
| created_at | DATETIME | Creation timestamp |

### 4.10 custom_prompts
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| company_id | INT (FK) | Reference to companies |
| prompt | TEXT | User's custom prompt |
| response | TEXT | AI response |
| created_at | DATETIME | Creation timestamp |

### 4.11 api_configs
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| name | VARCHAR(100) | API name |
| api_type | VARCHAR(50) | Type (google_maps, scraper, email, etc.) |
| config_data | JSON | Configuration as JSON |
| is_active | BOOLEAN | Active status |
| created_at | DATETIME | Creation timestamp |
| updated_at | DATETIME | Last update timestamp |

### 4.12 users
| Column | Type | Description |
|--------|------|-------------|
| id | INT (PK) | Auto-increment primary key |
| username | VARCHAR(100) | Unique username |
| email | VARCHAR(255) | User email |
| password_hash | VARCHAR(255) | Hashed password |
| is_admin | BOOLEAN | Admin flag |
| created_at | DATETIME | Creation timestamp |

---

## 5. UI/UX Specification

### 5.1 Layout Structure

**Sidebar Navigation (Collapsed by default)**
- Width: 250px expanded, 60px collapsed
- Background: #1a1a2e (dark navy)
- Text: White
- Active item: #16213e background, left border accent

**Top Header**
- Height: 60px
- Background: White
- Shadow: 0 2px 4px rgba(0,0,0,0.1)
- Contains: Toggle sidebar button, page title, user dropdown

**Main Content Area**
- Background: #f5f6fa (light gray)
- Padding: 20px
- Max-width: 1400px centered

### 5.2 Color Palette

| Role | Color | Hex |
|------|-------|-----|
| Primary | Deep Blue | #1a1a2e |
| Secondary | Navy Blue | #16213e |
| Accent | Coral Orange | #e94560 |
| Success | Green | #28a745 |
| Warning | Amber | #ffc107 |
| Info | Cyan | #17a2b8 |
| Danger | Red | #dc3545 |
| Background | Light Gray | #f5f6fa |
| Card Background | White | #ffffff |
| Text Primary | Dark Gray | #2d3436 |
| Text Secondary | Medium Gray | #636e72 |
| Border | Light Gray | #dfe6e9 |

### 5.3 Typography

| Element | Font | Size | Weight |
|---------|------|------|--------|
| Headings H1 | Inter | 32px | 700 |
| Headings H2 | Inter | 28px | 600 |
| Headings H3 | Inter | 24px | 600 |
| Headings H4 | Inter | 20px | 600 |
| Body | Inter | 14px | 400 |
| Small | Inter | 12px | 400 |
| Button | Inter | 14px | 500 |

**Fallback Fonts:** -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif

### 5.4 Spacing System

- Base unit: 4px
- XS: 4px
- SM: 8px
- MD: 16px
- LG: 24px
- XL: 32px
- XXL: 48px

### 5.5 Components

**Cards**
- Background: White
- Border-radius: 8px
- Shadow: 0 2px 8px rgba(0,0,0,0.08)
- Padding: 20px

**Buttons**
- Primary: #e94560 background, white text, 6px border-radius
- Secondary: White background, #1a1a2e border
- Sizes: SM (28px), MD (36px), LG (44px)
- Hover: Slight darkening, subtle shadow

**Tables**
- Header: #f8f9fa background
- Rows: Alternating white/#fafafa
- Hover: #f0f4ff
- Border: 1px solid #dfe6e9

**Forms**
- Input height: 40px
- Border: 1px solid #dfe6e9
- Focus: 2px solid #e94560
- Border-radius: 6px

**Badges/Pills**
- Small, rounded pills
- Colors match status (success, warning, info, danger)

---

## 6. Functionality Specification

### 6.1 Authentication
- Simple session-based authentication
- Admin can add/manage users
- All pages require login except /login

### 6.2 Dashboard
**Metrics Displayed:**
- Total Leads (count of companies)
- Websites Crawled (companies with status 'crawled')
- Emails Found (unique emails in contacts table)
- Companies Analyzed (companies with AI analysis)
- Emails Generated (count of emails)
- Emails Sent (emails with status 'sent')

**Quick Actions:**
- Start New Lead Search
- View Recent Companies
- Recent AI Analysis

### 6.3 Lead Search Module

**Search Form:**
- Business Category (text input, required)
- Country (dropdown/search, required)
- State (text input, optional)
- City (text input, required)
- Number of Leads (number input, default: 20, max: 100)
- Keyword (text input, optional - additional filter)

**Results Table:**
| Column | Description |
|--------|-------------|
| Company | Company name (linked) |
| Website | Website URL (linked, opens new tab) |
| Phone | Phone number |
| Rating | Star rating display |
| Reviews | Review count |
| Status | Badge (pending/crawled/analyzed/emailed) |
| Actions | View, Crawl, Analyze, Generate Email |

**Actions:**
- View: Opens company detail page
- Crawl: Initiates web crawling
- Analyze: Runs AI analysis
- Generate Email: Opens email generator for this company

### 6.4 Company Details Page

**Sections:**
1. **Company Header**
   - Name, category, location
   - Status badge
   - Action buttons

2. **Basic Information Card**
   - All scraped data displayed
   - Edit capability for manual corrections

3. **Products Tab**
   - List of extracted products
   - Each with all product details

4. **Services Tab**
   - List of services
   - Descriptions

5. **Certifications Tab**
   - List of certifications with dates

6. **Markets Tab**
   - Countries served, exported, imported

7. **Social Media Tab**
   - All social links

8. **AI Analysis Tab**
   - Company Analysis card
   - Product Analysis card
   - Export/Import Intelligence card
   - Sales Opportunities card
   - Competitor Analysis card

9. **Emails Tab**
   - Generated emails
   - Send status
   - Email preview

10. **Custom AI Tab**
    - Custom prompt history
    - New custom prompt form

**Export Button:** Export all company data (CSV/Excel)

### 6.5 AI Modules

#### 6.5.1 Company Analysis
**Input:** Scraped website content, products, services

**Output (JSON):**
```json
{
  "industry": "string",
  "business_model": "string",
  "company_type": "string",
  "target_customers": "string",
  "markets_served": ["string"],
  "strengths": ["string"],
  "weaknesses": ["string"],
  "technology_used": ["string"],
  "website_quality": "good|average|poor",
  "contact_methods": ["string"],
  "growth_indicators": ["string"],
  "digital_presence": "string"
}
```

#### 6.5.2 Product Analysis
**Input:** Product name, description, context

**Output (JSON):**
```json
{
  "products": [
    {
      "product_name": "string",
      "category": "string",
      "material": "string",
      "industry": "string",
      "applications": ["string"],
      "manufacturing_process": "string",
      "din_standard": "string",
      "iso_standard": "string",
      "astm_standard": "string",
      "hs_code": "string",
      "product_description": "string",
      "export_readiness": boolean,
      "oem_available": boolean,
      "moq": "string"
    }
  ]
}
```

#### 6.5.3 Export & Import Intelligence
**Input:** Company data, products, services, countries

**Output (JSON):**
```json
{
  "products_manufactured": ["string"],
  "products_exported": ["string"],
  "products_likely_imported": ["string"],
  "industries_served": ["string"],
  "countries_mentioned": ["string"],
  "possible_export_markets": ["string"],
  "potential_import_markets": ["string"],
  "suggested_new_markets": ["string"],
  "manufacturing_strengths": ["string"],
  "certifications": ["string"],
  "packaging_types": ["string"],
  "oem_capability": boolean,
  "private_label_capability": boolean,
  "production_capacity": "string",
  "factory_type": "string",
  "trade_opportunities": ["string"],
  "buyer_personas": ["string"],
  "suggested_distributors": ["string"],
  "suggested_importers": ["string"],
  "suggested_exporters": ["string"],
  "suggested_industries": ["string"],
  "competitive_advantages": ["string"],
  "potential_risks": ["string"],
  "important_notes": ["string"],
  "margin_estimation": {
    "category": "Low|Medium|High|Very High",
    "confidence": "Low|Medium|High",
    "reasoning": "string"
  }
}
```

#### 6.5.4 AI Sales Opportunities
**Input:** Company data, industry context

**Output (JSON):**
```json
{
  "opportunities": [
    {
      "opportunity": "AI Chatbot",
      "rank": 5,
      "rank_display": "★★★★★"
    },
    ...
  ]
}
```

#### 6.5.5 Competitor Analysis
**Input:** Company data, industry context

**Output (JSON):**
```json
{
  "likely_competitors": ["string"],
  "business_positioning": "string",
  "market_segment": "string",
  "product_comparison": ["string"],
  "digital_comparison": ["string"],
  "strength_comparison": ["string"],
  "weakness_comparison": ["string"]
}
```

#### 6.5.6 Personalized Outreach Email
**Input:** Company data, any specific observation from website

**Output (JSON):**
```json
{
  "subject": "string",
  "hook": "string",
  "body": "string (max 120 words)"
}
```

**Rules:**
- Mention one observation from website
- Never invent facts
- Maximum 120 words
- End with one simple question
- Professional tone
- Avoid clichés

#### 6.5.7 Custom AI Prompt
**Input:** User's custom prompt text

**Output:** AI response (text or structured based on prompt)

### 6.6 Email Module

**Features:**
- Generate initial outreach email
- Generate 3 follow-up emails
- Edit generated emails
- Regenerate option
- Make shorter option
- Make more professional option
- Copy to clipboard
- Send via SMTP

**Email Display:**
- Subject field
- Body (rich text display)
- Action buttons: Regenerate, Shorter, More Professional, Copy, Send

### 6.7 Export Module

**Export Options:**
- CSV format
- Excel format (.xlsx)

**Export Scope:**
- All companies
- Selected companies
- Filtered results

**Fields Included:**
- Company basic info
- Contact info
- Products (as JSON or expanded)
- Services (as JSON or expanded)
- AI Analysis summary
- Generated emails

### 6.8 Settings

**Sections:**
1. **Profile Settings**
   - Username
   - Email
   - Password change

2. **SMTP Settings**
   - SMTP Host
   - SMTP Port
   - SMTP Username
   - SMTP Password
   - Use TLS
   - From Email
   - From Name
   - Test connection button

3. **API Configuration**
   - Ollama URL
   - Default Model
   - Google Maps API Key (optional)
   - Test connection button

4. **Crawler Settings**
   - Max crawl depth (default: 2)
   - Request timeout
   - Retry attempts
   - User agent

### 6.9 Admin Panel - API Configuration

**Features:**
- Add new API configurations
- Edit existing APIs
- Enable/disable APIs
- API types supported:
  - Google Maps Scraper
  - Email Provider
  - AI Provider
  - Custom webhooks

**Fields:**
- API Name
- API Type
- Configuration (JSON)
- Active/Inactive toggle
- Test button

---

## 7. API Endpoints

### 7.1 Companies
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/companies | List all companies |
| GET | /api/companies/{id} | Get company details |
| PUT | /api/companies/{id} | Update company |
| DELETE | /api/companies/{id} | Delete company |
| POST | /api/companies/{id}/crawl | Initiate crawl |

### 7.2 Leads
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/leads/search | Search for leads |
| GET | /api/leads/results | Get search results |

### 7.3 AI
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/ai/analyze/{company_id} | Run full analysis |
| POST | /api/ai/company-analysis/{company_id} | Company analysis only |
| POST | /api/ai/product-analysis/{company_id} | Product analysis only |
| POST | /api/ai/intelligence/{company_id} | Export/Import intelligence |
| POST | /api/ai/sales-opportunities/{company_id} | Sales opportunities |
| POST | /api/ai/competitor-analysis/{company_id} | Competitor analysis |
| POST | /api/ai/custom-prompt/{company_id} | Custom prompt |

### 7.4 Emails
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/emails/generate/{company_id} | Generate outreach email |
| POST | /api/emails/send/{email_id} | Send email |
| GET | /api/emails/{company_id} | Get company emails |
| PUT | /api/emails/{id} | Update email |

### 7.5 Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/export/csv | Export to CSV |
| POST | /api/export/excel | Export to Excel |

### 7.6 Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/admin/apis | List API configs |
| POST | /api/admin/apis | Create API config |
| PUT | /api/admin/apis/{id} | Update API config |
| DELETE | /api/admin/apis/{id} | Delete API config |
| POST | /api/admin/apis/{id}/test | Test API config |

### 7.7 Settings
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/settings | Get settings |
| PUT | /api/settings | Update settings |
| POST | /api/settings/test-smtp | Test SMTP connection |

### 7.8 Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/login | User login |
| POST | /api/auth/logout | User logout |
| GET | /api/auth/me | Get current user |

---

## 8. Web Crawling Specification

### 8.1 Crawl Targets
**Primary Pages (Always Crawl):**
- Homepage (/)
- About (/about, /about-us, /aboutus)
- Contact (/contact, /contact-us, /contactus)
- Products (/products, /product, /our-products)
- Services (/services, /service, /our-services)

**Secondary Pages (Crawl if linked from primary):**
- Product details (linked from products page)
- Service details (linked from services page)

### 8.2 Crawl Rules
- Maximum depth: 2
- Do NOT crawl:
  - /blog
  - /news
  - /careers
  - /jobs
  - /privacy
  - /terms
  - /cookies
  - /sitemap
  - /robots.txt

### 8.3 Data to Extract
- Company name (from title, h1, logo alt)
- Business description (from meta, about section)
- Products (from products page)
- Services (from services page)
- Contact information (from contact page)
- Email addresses (mailto: links, regex patterns)
- Phone numbers (tel: links, regex patterns)
- Physical address
- Social media links
- Certifications (ISO, CE, etc.)
- Countries served
- Manufacturing capabilities
- OEM/ODM availability
- Private label availability

### 8.4 Retry Logic
- Max retries: 3
- Backoff: Exponential (2s, 4s, 8s)
- Timeout per page: 30 seconds

---

## 9. AI Prompt Specifications

### 9.1 Base Rules
All AI prompts must:
1. Never invent company facts not present in scraped content
2. Clearly distinguish extracted facts from AI inferences
3. Base every observation on scraped website content
4. State uncertainty where appropriate
5. Produce structured JSON for backend processing
6. Produce clean markdown for user display

### 9.2 Prompt Templates

**Company Analysis Prompt Template:**
```
Analyze the following company information and provide a structured analysis.

Company Name: {company_name}
Website: {website}
Business Category: {category}
Description: {description}

Products: {products}

Services: {services}

INSTRUCTIONS:
1. Extract facts only from the provided information
2. Clearly label any inferences with "INFERENCE:"
3. Provide your response in valid JSON format
4. If information is not available, state "Not specified" or "Unknown"
```

**Email Generation Prompt Template:**
```
Generate a personalized outreach email for the following company.

Company: {company_name}
Website: {website}
Industry: {industry}
Products/Services: {products_services}

Website Observation: {specific_observation_from_website}

RULES:
- Mention ONE specific observation from the website
- NEVER invent facts
- Maximum 120 words
- End with ONE simple question
- Professional but personal tone
- NO clichés like "I hope this email finds you well"
- NO generic statements

Provide JSON with: subject, hook, body
```

---

## 10. Configuration Management

### 10.1 Environment Variables (.env)
```
# Flask
FLASK_APP=app
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database
DB_HOST=localhost
DB_PORT=3306
DB_NAME=growth_os
DB_USER=root
DB_PASSWORD=password

# Ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=qwen3

# SMTP
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=true
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_FROM_NAME=GrowthOS

# Crawler
CRAWL_TIMEOUT=30
CRAWL_MAX_RETRIES=3
CRAWL_MAX_DEPTH=2

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=
```

### 10.2 Database API Configuration
APIs can also be configured via the admin panel and stored in the `api_configs` table as JSON.

---

## 11. Error Handling

### 11.1 HTTP Status Codes
| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 429 | Too Many Requests |
| 500 | Server Error |

### 11.2 Error Response Format
```json
{
  "error": true,
  "message": "Human readable error message",
  "code": "ERROR_CODE",
  "details": {} // Optional additional details
}
```

### 11.3 Logging
All errors and significant events logged with Loguru:
- Timestamp
- Level (DEBUG, INFO, WARNING, ERROR)
- Module
- Message
- Extra context

---

## 12. cPanel Compatibility

The application is designed to be cPanel compatible:

1. **Database**: Works with MySQL databases available in cPanel
2. **Python**: Compatible with cPanel's Python selector
3. **Dependencies**: All installable via pip
4. **Static Files**: Serve correctly with cPanel's Apache configuration
5. **Environment**: Uses .env file, no server-specific configuration
6. **Ports**: Runs on standard HTTP (80/443) via WSGI

**Deployment Note:** 
- Create a Python application in cPanel
- Set the application root to the project directory
- Configure the virtual environment
- Set WSGI script to run.py

---

## 13. Acceptance Criteria

### 13.1 Core Functionality
- [ ] User can search for businesses by category, country, city
- [ ] Application collects business data from Google Maps (simulated/mocked initially)
- [ ] Application can crawl company websites
- [ ] Data is extracted and stored in MySQL
- [ ] AI analysis works with Qwen 3 via Ollama
- [ ] Personalized outreach emails can be generated
- [ ] Emails can be sent via SMTP
- [ ] Data can be exported to CSV and Excel

### 13.2 UI/UX
- [ ] All sidebar menu items are functional
- [ ] Dashboard shows correct statistics
- [ ] Lead search returns results
- [ ] Company details page displays all information
- [ ] AI analysis results are properly formatted
- [ ] Email generator works correctly
- [ ] Export functionality works for CSV and Excel
- [ ] Settings page saves configurations

### 13.3 Technical
- [ ] Application starts without errors
- [ ] Database tables are created correctly
- [ ] API endpoints return proper responses
- [ ] Error handling works correctly
- [ ] Logging is functional
- [ ] Configuration via .env works
- [ ] Admin panel API management works

### 13.4 Admin Features
- [ ] Admin can view API configurations
- [ ] Admin can add new API configurations
- [ ] Admin can edit existing API configurations
- [ ] Admin can enable/disable APIs
- [ ] API changes are saved to database

---

## 14. Future-Ready Architecture

The codebase is structured to easily add:
- LinkedIn enrichment
- CRM integrations (Salesforce, HubSpot)
- Bulk email campaigns
- Scheduled emails
- AI-powered follow-ups
- User authentication with roles
- Multi-tenant SaaS architecture
- Stripe subscriptions
- Team collaboration features
- Webhooks for external integrations
- REST API for third-party access
- Advanced analytics dashboard
- Browser extension
- Chrome automation
- Email reply detection
- Lead scoring system
- Multi-model AI support

---

*Specification Version: 1.0*
*Last Updated: 2026-07-17*
