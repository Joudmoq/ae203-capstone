# AI Meeting Assistant

This project was developed as part of the Building Applications on Language Models (AE-203) course at SDAIA Academy.

## Problem

Taking notes during meetings can be difficult, especially when there is a lot of information being discussed. Sometimes, we do not have enough time to write everything down, which can lead to missing important information such as decisions, tasks, and deadlines.

## Proposed Solution

The idea of this project is to use an LLM to convert meeting transcripts into structured outputs.

The user enters a meeting transcript through a web interface, and the application returns:

- Meeting date.
- Meeting summary.
- Decisions made during the meeting.
- Tasks, assigned people, and deadlines.
- Next meeting details.

The user can also download the generated report as a PDF.

The application supports both Arabic and English transcripts.

## Why It Matters

This application helps users review meetings without going through the entire transcript. It also makes it easier to keep track of decisions, tasks, and responsibilities without having to manually organize meeting notes.

## Data Used

We used sample meeting transcripts in Arabic and English to test the application, including cases with missing information and changes in decisions.

No training dataset was required since we used a pre-trained LLM.

## Technologies Used

- Python
- Gemini 2.5 Flash Lite
- OpenRouter API
- OpenAI Python SDK
- FastAPI
- Pydantic
- FastMCP
- FPDF2
- HTML, CSS, and JavaScript

## Implementation

### Structured Outputs

We use JSON Schema and the `response_format` parameter to define the structure of the generated summary. Pydantic is used to validate the output.

### Tool Calling and MCP

The model uses Tool Calling to request the current date. FastMCP is used to register and execute the following tools:

- `get_current_date`: Retrieves today's date in Saudi Arabia.
- `generate_pdf`: Generates a PDF report containing the structured meeting summary.

### User Interface

The frontend allows users to enter a meeting transcript, view the extracted information, and download the PDF report.

## How to Run

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment (Windows)

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install the required libraries

```bash
pip install -r requirements.txt
```

### 4. Set up the environment variables

Create a `.env` file and add the following:

```env
OPENROUTER_API_KEY=your_api_key_here
BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=google/gemini-2.5-flash-lite
```

### 5. Run the application

```bash
python -m uvicorn main:app
```

### 6. Open the application

Web interface: http://127.0.0.1:8000/

Swagger UI: http://127.0.0.1:8000/docs

Enter a meeting transcript, click **Generate Summary**, and download the PDF report.

## Screenshots

### User Interface

![User Interface](screenshots/interface.png)

### Generated Summary

![Generated Summary](screenshots/summary.png)

### PDF Report

![PDF Report](screenshots/report.png)


## References

- [SDAIA Academy GitHub](https://github.com/SDAIAAcademy)
- [OpenRouter Documentation](https://openrouter.ai/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [FastMCP Documentation](https://gofastmcp.com/)