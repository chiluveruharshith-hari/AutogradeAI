from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from pathlib import Path
import os
from dotenv import load_dotenv
import json
from pydantic import BaseModel
import PyPDF2
from docx import Document
import uvicorn

# Load environment variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Create FastAPI app
app = FastAPI(title="AI Assignment Evaluator", version="1.0.0")

# Add CORS middleware to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads folder
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Pydantic models
class EvaluationRequest(BaseModel):
    student_answer: str
    reference_answer: str
    total_marks: int = 100

class FileUploadResponse(BaseModel):
    filename: str
    text: str

# Helper functions for text extraction
def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    text = ""
    try:
        with open(file_path, "rb") as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"Error extracting from PDF: {e}")
    return text

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        print(f"Error extracting from DOCX: {e}")
        return ""

def extract_text_from_txt(file_path):
    """Extract text from TXT file"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"Error extracting from TXT: {e}")
        return ""

def extract_text_from_file(file_path):
    """Extract text based on file type"""
    ext = str(file_path).split(".")[-1].lower()
    
    if ext == "pdf":
        return extract_text_from_pdf(file_path)
    elif ext == "docx":
        return extract_text_from_docx(file_path)
    elif ext == "txt":
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def evaluate_with_ai(student_answer, reference_answer, total_marks):
    """Evaluate using Google Gemini API"""
    if not os.getenv("GOOGLE_API_KEY"):
        raise HTTPException(status_code=500, detail="Google API Key not configured in .env file")

    model = genai.GenerativeModel('gemini-3-flash-preview')
    
    prompt = f"""You are an expert assignment evaluator.

Student Answer:
{student_answer}

Reference Answer:
{reference_answer}

Evaluate the student's answer based on the reference answer/rubric and provide:
1. Overall Score (0-{total_marks}): Based on correctness, completeness, and clarity
2. Correctness Score (0-100): Is it factually accurate?
3. Completeness Score (0-100): Does it cover all key points?
4. Clarity Score (0-100): Is it well-written and clear?
5. Strengths (2-3 bullet points): What's good about this answer?
6. Weaknesses (2-3 bullet points): What needs improvement?
7. Suggestions (3-4 bullet points): How can the student improve?

Format response as valid JSON ONLY with these exact keys:
{{
    "overall_score": <number>,
    "correctness_score": <number>,
    "completeness_score": <number>,
    "clarity_score": <number>,
    "strengths": [<string>, <string>],
    "weaknesses": [<string>, <string>],
    "suggestions": [<string>, <string>, <string>],
    "feedback": "<detailed feedback paragraph>"
}}

Return ONLY valid JSON, no other text."""
    
    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean up the response if it has markdown code blocks
        if result_text.startswith("```"):
            # Extract content between triple backticks
            lines = result_text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines[-1].startswith("```"):
                lines = lines[:-1]
            result_text = "\n".join(lines).strip()
            # If it still starts with 'json', remove that too
            if result_text.lower().startswith("json"):
                result_text = result_text[4:].strip()
        
        result = json.loads(result_text)
        return result
    except json.JSONDecodeError as e:
        print(f"JSON Parse Error. Raw response: {response.text}")
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response: {str(e)}")
    except Exception as e:
        print(f"Gemini API Error: {e}")
        raise HTTPException(status_code=500, detail=f"AI evaluation failed: {str(e)}")

# Routes
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0", "api_key_configured": bool(os.getenv("GOOGLE_API_KEY"))}

@app.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Upload and extract text from file"""
    try:
        # Save file temporarily
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as f:
            contents = await file.read()
            f.write(contents)
        
        # Extract text
        text = extract_text_from_file(file_path)
        
        # Clean up: You might want to delete the file after extraction or keep it
        # os.remove(file_path) 
        
        return {
            "filename": file.filename,
            "text": text
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"File processing failed: {str(e)}")

@app.post("/evaluate")
async def evaluate_assignment(request: EvaluationRequest):
    """Evaluate assignment and return results"""
    try:
        # Validate inputs
        if not request.student_answer.strip():
            raise HTTPException(status_code=400, detail="Student answer is required")
        if not request.reference_answer.strip():
            raise HTTPException(status_code=400, detail="Reference answer/rubric is required")
        
        # Evaluate using AI
        result = evaluate_with_ai(
            request.student_answer,
            request.reference_answer,
            request.total_marks
        )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

# Run server
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
