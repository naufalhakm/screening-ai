# 🧠 AI Job Screening System

A clean, maintainable backend service for automated job candidate evaluation using AI.

## 📁 Project Structure

```
screening-ai/
├── core/
│   └── config.py              # Application configuration
├── api/
│   └── routes.py              # All API endpoints
├── models/
│   └── schemas.py             # Pydantic models for requests/responses
├── database/
│   ├── models.py              # SQLAlchemy database models
│   └── connection.py          # Database connection and session
├── services/
│   ├── ai_service.py          # OpenRouter AI integration
│   ├── file_service.py        # PDF processing and file handling
│   ├── evaluation_service.py  # Main evaluation logic
│   └── rag_service.py         # RAG implementation with ChromaDB
├── utils/
│   └── prompts.py             # AI prompt templates
├── storage/
│   ├── uploads/               # Uploaded PDF files
│   ├── temp/                  # Temporary files
│   └── vectors/               # ChromaDB vector storage
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variables template
└── README.md                  # This file
```

## 🚀 Quick Start

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/screening-ai.git
cd screening-ai
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your OpenRouter API key
```

4. **Run the application:**
```bash
python main.py
```

5. **Test the API:**
```bash
python test_real_cv.py
```

## 📋 API Endpoints

### 1. Upload Files
- **POST** `/upload`
- Upload CV and project report PDFs
- Returns file IDs for evaluation

### 2. Start Evaluation  
- **POST** `/evaluate`
- Start AI evaluation process
- Returns job ID for tracking

### 3. Get Results
- **GET** `/result/{job_id}`
- Retrieve evaluation results
- Polls until completion

### 4. Health Check
- **GET** `/health`
- Check service status

## 🏗️ Architecture Overview

### Clean Architecture Principles
- **Separation of Concerns**: Each layer has a single responsibility
- **Dependency Inversion**: Core logic doesn't depend on external services
- **Maintainability**: Simple, focused modules that are easy to test and modify

### Key Components

#### AIService (`services/ai_service.py`)
- Handles OpenRouter API communication
- Model fallback and retry logic
- JSON response parsing

#### FileService (`services/file_service.py`)
- PDF text extraction
- File upload and storage
- File validation

#### EvaluationService (`services/evaluation_service.py`)
- Orchestrates the evaluation pipeline
- CV and project analysis
- Final score calculation

#### RAGService (`services/rag_service.py`)
- ChromaDB vector database integration
- Context retrieval for enhanced evaluations
- Fallback mechanisms for reliability

## 🧮 Evaluation Process

1. **File Upload**: PDFs are validated and stored
2. **Text Extraction**: PDF content is extracted using pdfplumber/PyPDF2
3. **AI Analysis**: Three-stage evaluation:
   - CV evaluation (20% weight)
   - Project evaluation (80% weight)  
   - Final summary generation
4. **Score Calculation**: Weighted final score
5. **Result Storage**: Results saved to database

## 🛠️ Configuration

Key settings in `core/config.py`:
- **OpenRouter API**: Configure with your API key
- **Models**: DeepSeek and Gemini with fallbacks
- **Storage**: Local file storage paths
- **Database**: SQLite for simplicity

## 🧪 Testing

### Automated Testing
```bash
python test_real_cv.py
```

### Manual Testing (Postman)
1. **Upload**: POST `/upload` with PDF files
2. **Evaluate**: POST `/evaluate` with job details
3. **Results**: GET `/result/{job_id}` to check status

## 📈 Benefits of This Structure

### 1. **Maintainability**
- Single responsibility per module
- Clear separation of concerns
- Easy to locate and modify code

### 2. **Testability**
- Services can be tested independently
- Mock external dependencies easily
- Clear input/output contracts

### 3. **Scalability**
- Add new evaluation criteria easily
- Swap AI providers without major changes
- Extend with new file types or features

### 4. **Readability**
- Intuitive folder structure
- Self-documenting code organization
- Clear data flow

## 🔄 Data Flow

```
1. API Request → 2. Route Handler → 3. Service Layer → 4. Database/External APIs
                                                    ↓
5. API Response ← 6. Route Handler ← 7. Service Layer ← 8. Processed Results
```

## 🚀 Future Enhancements

- Add authentication and authorization
- Implement caching for better performance
- Add batch processing capabilities
- Integrate with cloud storage (AWS S3)
- Add comprehensive logging and monitoring
- Implement rate limiting

## 📄 License

MIT License - Feel free to use and modify as needed.