# I Ching Oracle Web Application

## Overview

This is a Flask-based web application that combines ancient I Ching divination wisdom with modern AI interpretation capabilities. The application allows users to ask questions, generates traditional hexagrams through simulated coin tosses, and provides AI-powered interpretations using xAI's Grok model.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Database**: SQLAlchemy ORM with SQLite as default (configurable via DATABASE_URL environment variable)
- **Session Management**: Flask sessions with ProxyFix middleware for production deployment
- **API Integration**: OpenAI GPT-4o for interpretation generation

### Frontend Architecture
- **Template Engine**: Jinja2 (Flask's default)
- **CSS Framework**: Bootstrap 5 for responsive design
- **JavaScript**: Vanilla JavaScript for client-side interactions
- **Icons**: Feather Icons for consistent iconography
- **Fonts**: Google Fonts (Inter for body text, Crimson Text for headings)

### Data Storage
- **Primary Database**: SQLite (default) with PostgreSQL support via environment configuration
- **Session Storage**: Server-side Flask sessions
- **Static Assets**: Traditional Flask static file serving

## Key Components

### Core Services
1. **IChingService** (`iching_service.py`)
   - Handles hexagram generation using traditional coin toss method
   - Loads hexagram data from JSON file
   - Manages line transformations and related hexagram calculations

2. **OpenAIService** (`openai_service.py`)
   - Integrates with xAI Grok API for interpretation generation
   - Provides fallback interpretation system when API is unavailable
   - Handles error recovery and logging

3. **Database Models** (`models.py`)
   - `DivinationSession`: Stores user questions, hexagram results, and interpretations
   - Tracks session history with timestamps and browser session IDs

### Web Interface
- **Routes** (`routes.py`): Handles HTTP requests and response logic
- **Templates**: Responsive HTML templates with Bootstrap styling
- **Static Assets**: CSS, JavaScript, and styling resources

## Data Flow

1. **User Input**: User submits a question through the web interface
2. **Hexagram Generation**: System simulates traditional I Ching coin toss method to generate 6-line hexagram
3. **Line Analysis**: Identifies moving lines and calculates related hexagram if applicable
4. **AI Interpretation**: Sends question and hexagram data to xAI Grok for personalized interpretation
5. **Database Storage**: Saves complete divination session to database
6. **Response Display**: Returns formatted interpretation with hexagram visualization to user

## External Dependencies

### Required APIs
- **xAI Grok**: Primary interpretation engine (requires XAI_API_KEY environment variable)

### Python Libraries
- Flask: Web framework
- SQLAlchemy: Database ORM
- OpenAI: API client library
- Werkzeug: WSGI utilities and middleware

### Frontend Dependencies
- Bootstrap 5: CSS framework (CDN)
- Feather Icons: Icon library (CDN)
- Google Fonts: Typography (CDN)

## Deployment Strategy

### Environment Configuration
- **SESSION_SECRET**: Flask session encryption key
- **DATABASE_URL**: Database connection string (defaults to SQLite)
- **XAI_API_KEY**: Required for AI interpretations

### Production Considerations
- ProxyFix middleware configured for reverse proxy deployment
- Database connection pooling with health checks
- Fallback interpretation system for API failures
- Logging configured for debugging and monitoring

### Development Setup
- SQLite database with automatic table creation
- Debug mode enabled in development
- Hot reloading through Flask's built-in development server

The application is designed to be easily deployable on platforms like Replit, Heroku, or similar PaaS providers with minimal configuration requirements.

## Recent Changes: Latest modifications with dates

### 2025-07-25: Data Integrity Fixes
- **Fixed Critical Trigram Issue**: Discovered and corrected that JSON hexagram data has upper/lower trigrams reversed from standard I Ching calculations
- **Updated Trigram Calculations**: System now calculates trigrams directly from generated lines, overriding incorrect stored values
- **Enhanced Validation System**: `/validate-hexagrams` now clearly shows calculated vs stored trigram values, highlighting discrepancies
- **Visual Representation Fixes**: Corrected hexagram line display to properly show yang/yin patterns matching generated lines

### Earlier Changes:
- Fixed unresponsive "Start your divination" button by resolving CSS z-index conflict in hero section
- Created comprehensive hexagram validation system at `/validate-hexagrams` 
- Built mobile-friendly debugging interface at `/mobile-debug` for testing navigation without browser console