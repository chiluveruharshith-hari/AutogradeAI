# GradeFlow AI - Assignment Evaluator

A modern, AI-powered tool to evaluate student assignments using Google's Gemini API. This application provides detailed feedback, scores, and improvement suggestions by comparing student answers against a reference rubric.

## 🚀 Features
- **File Support**: Drag and drop PDF, DOCX, or TXT files.
- **AI-Powered**: Uses Gemini 1.5 Flash for fast and intelligent evaluation.
- **Visual Reports**: Premium UI with score breakdown and visual metrics.
- **Copy to Clipboard**: Easily share evaluation results.

---

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.9+ installed.
- A Google Gemini API Key. [Get one here](https://aistudio.google.com/app/apikeys).

### 2. Backend Setup
1. Navigate to the `backend` folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Open the `.env` file and paste your API key:
   ```env
   GOOGLE_API_KEY=your_key_here
   ```
4. Run the backend server:
   ```bash
   python main.py
   ```
   *The backend will run on http://localhost:8000*

### 3. Frontend Setup
Simply open `frontend/index.html` in any modern web browser. 

Alternatively, serve it using Python:
```bash
cd frontend
python -m http.server 5000
```
*Visit http://localhost:5000 in your browser.*

---

## 📂 Project Structure
```
ai-assignment-evaluator/
├── backend/
│   ├── main.py         # FastAPI application logic
│   ├── requirements.txt # Python dependencies
│   ├── .env            # Environment variables (API Key)
│   └── uploads/        # Directory for temporary file storage
├── frontend/
│   └── index.html      # Premium single-file UI (HTML/CSS/JS)
└── README.md           # This file
```

## 🧪 Testing the app
1. Enter a **Reference Answer** (e.g., "The capital of France is Paris. It is known for the Eiffel Tower.")
2. Upload a **Student Answer** or type it in (e.g., "Paris is the capital of France.")
3. Set the **Total Marks** and click **Evaluate Assignment**.
4. View the AI-generated feedback!
