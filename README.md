# Resume & Job Match Agent

An AI-powered resume analysis and job matching system that helps job seekers optimize their resumes and prepare for interviews.

## Features

- **Resume Analysis**: Upload or paste your resume to get comprehensive analysis
- **Job Matching**: Compare your resume against job descriptions with AI-powered scoring
- **ATS Optimization**: Get keyword coverage analysis and optimization tips
- **Resume Rewriting**: Automatically rewrite resume bullets in STAR format
- **Interview Prep**: Generate customized interview questions and preparation materials
- **Multi-Format Support**: Accepts PDF, DOCX, and plain text resumes

## Architecture

This project implements a multi-agent architecture:

- **Analyzer Agent**: Extracts structured data from resumes and job descriptions
- **Matcher Agent**: Compares resume against job requirements and generates match score
- **Editor Agent**: Rewrites resume content to better align with job requirements
- **Coach Agent**: Generates interview preparation questions and guidance

### Tech Stack

- **Backend**: FastAPI, Python 3.11+
- **LLM Integration**: LiteLLM (supports OpenAI, Anthropic, and more)
- **Document Parsing**: PyPDF2, python-docx, pdfplumber
- **Storage**: JSON file storage (upgradeable to SQLite)
- **Frontend**: Vanilla HTML, CSS, JavaScript

## Project Structure

```
resume-job-match-agent/
├── backend/
│   ├── agents/           # AI agents (analyzer, matcher, editor, coach)
│   ├── api/              # FastAPI application and endpoints
│   ├── core/             # Core utilities (LLM wrapper, orchestrator, parsers)
│   ├── models/           # Pydantic data models
│   ├── storage/          # Data storage layer
│   └── utils/            # Utility functions (metrics calculator)
├── frontend/             # Web interface
├── data/sessions/        # Stored analysis sessions
└── requirements.txt      # Python dependencies
```

## Installation

### Prerequisites

- Python 3.11 or higher
- OpenAI API key (or other LLM provider)

### Setup Steps

1. **Clone the repository**
   ```bash
   cd resume-job-match-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   EXTRACTION_MODEL=gpt-4o-mini
   SCORING_MODEL=gpt-4o-mini
   REWRITING_MODEL=gpt-4
   COACHING_MODEL=gpt-4
   ```

5. **Run the application**
   ```bash
   # From the project root
   python -m uvicorn backend.api.main:app --reload --port 8000
   ```

6. **Access the application**
   
   Open your browser and navigate to: `http://localhost:8000`

## Usage

### Web Interface

1. **Analyze Resume**
   - Paste your resume text or upload a file (PDF/DOCX/TXT)
   - Paste the target job description
   - Optionally specify seniority level and location
   - Click "Analyze Match"

2. **View Results**
   - See your overall match score (0-100)
   - Review strengths and gaps
   - Get ATS optimization tips
   - View detailed metrics

3. **Generate Improved Resume**
   - Click "Generate Improved Resume"
   - Get rewritten professional summary
   - Get improved work experience bullets in STAR format
   - See before/after comparisons

4. **Interview Preparation**
   - Click "Get Interview Prep"
   - Receive customized technical questions
   - Get behavioral interview questions
   - Review scenario-based questions
   - See suggested questions to ask the interviewer

### API Endpoints

#### POST /api/analyze
Analyze resume against job description

**Request:**
```bash
curl -X POST "http://localhost:8000/api/analyze" \
  -F "resume_text=Your resume text here" \
  -F "job_description=Job description here"
```

**Response:**
```json
{
  "success": true,
  "data": {
    "session_id": "uuid",
    "match_score": 75.5,
    "strengths": ["..."],
    "gaps": ["..."],
    "ats_tips": ["..."]
  }
}
```

#### POST /api/rewrite
Generate improved resume content

**Request:**
```bash
curl -X POST "http://localhost:8000/api/rewrite" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "uuid", "sections": ["summary", "experience"]}'
```

#### POST /api/interview-prep
Generate interview preparation materials

**Request:**
```bash
curl -X POST "http://localhost:8000/api/interview-prep" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "uuid", "include_star_stories": true}'
```

#### GET /api/sessions/{session_id}
Retrieve a saved analysis session

#### GET /api/sessions
List recent analysis sessions

## Model Configuration

The system uses different models for different tasks to optimize cost and performance:

- **Extraction & Scoring**: `gpt-4o-mini` (cheap, fast)
- **Rewriting**: `gpt-4` (high quality content generation)
- **Coaching**: `gpt-4` (thoughtful interview prep)

You can customize these in your `.env` file.

## LiteLLM Integration

This project uses LiteLLM for flexible model routing:

- Single interface for multiple providers (OpenAI, Anthropic, Azure, etc.)
- Automatic retries and error handling
- Easy model switching without code changes
- Cost optimization through model routing

To use a different provider:
```env
# Use Anthropic instead
ANTHROPIC_API_KEY=your_key
EXTRACTION_MODEL=claude-3-haiku-20240307
REWRITING_MODEL=claude-3-sonnet-20240229
```

## Key Metrics

The system calculates:

- **Required Skills Match**: Percentage of must-have skills present
- **Keyword Coverage**: ATS keyword matching percentage
- **Experience Match**: Years of experience comparison
- **Overall Score**: Weighted combination of all metrics

**Scoring Formula:**
- 50% Required Skills Match
- 25% Keyword Coverage
- 15% Preferred Skills Match
- 10% Experience Match

## Development

### Running Tests

```bash
pytest tests/
```

### Project Extensions

Future enhancements could include:

- SQLite database for better session management
- User authentication and profiles
- Resume template generation
- LinkedIn profile optimization
- Salary insights and negotiation tips
- Application tracking
- Email notifications

## Cost Estimation

Approximate costs per analysis (using OpenAI):

- Resume analysis: $0.02 - $0.05
- Resume rewriting: $0.05 - $0.10
- Interview prep: $0.03 - $0.08

**Total per complete workflow: ~$0.10 - $0.23**

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure you're running from the project root and virtual environment is activated

2. **LiteLLM errors**: Verify your API key is set correctly in `.env`

3. **File parsing errors**: Ensure uploaded files are valid PDF/DOCX/TXT format

4. **CORS errors**: If using a different frontend URL, update CORS settings in `backend/api/main.py`

## Contributing

Contributions are welcome! Areas for improvement:

- Add support for more file formats
- Implement caching for API calls
- Add support for more LLM providers
- Improve metrics algorithms
- Add more comprehensive tests

## License

MIT License - feel free to use this project for learning or commercial purposes.

## Acknowledgments

Built with:
- FastAPI for the backend API
- LiteLLM for LLM integration
- Modern browser APIs for the frontend
- OpenAI GPT models for AI capabilities

---

**Note**: This is a V1 implementation focused on learning agent design patterns. It prioritizes clarity and measurable outcomes over production-grade features.
