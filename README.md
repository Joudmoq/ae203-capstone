# AI Meeting Assistant

This project was developed as part of the Building Applications on Language Models (AE-203) course at SDAIA Academy.

## Problem

Taking notes during meetings can be difficult, especially when there is a lot of information being discussed. Sometimes, we do not have enough time to write everything down, which can lead to missing important information such as decisions, tasks, and deadlines. Going through the entire meeting transcript afterward can also be time-consuming.

## Proposed Solution

The idea of this project is to use an LLM to convert meeting transcripts into structured outputs.

The user provides a meeting transcript, and the application returns:

- A summary of the meeting.
- Decisions made during the meeting.
- Tasks, assigned people, and deadlines.
- The next meeting, if mentioned.

The application supports Arabic and English transcripts. If some information is missing, the model is instructed to return `null` instead of guessing.

## Why It Matters

This application helps users review meetings without having to go through the entire transcript. It also makes it easier to keep track of tasks and responsibilities.

Using structured outputs allows the extracted information to be used later in other applications, such as task management systems.

## Data Used

No dataset was needed to build or train the model since we used a pre-trained LLM.

We used sample meeting transcripts in Arabic and English to test the application, including meetings with missing information and changes in decisions or deadlines.

## Technologies Used

- Python
- Gemini 2.5 Flash Lite
- OpenRouter API
- OpenAI Python SDK
- Pydantic
- FastAPI

## How It Works

The meeting transcript is sent to the model along with a system prompt and a JSON Schema. We use the `response_format` parameter to specify the required output structure and Pydantic to validate the response.

The application is available through a FastAPI endpoint and can be tested using Swagger UI.

## How to Run

### 1. Create and activate a virtual environment

```bash
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install the required libraries

```bash
pip install -r requirements.txt
```

### 3. Set up the environment variables

Create a `.env` file and add the following:

```env
OPENROUTER_API_KEY=your_api_key_here
BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=google/gemini-2.5-flash-lite
```


### 4. Run the application

```bash
python -m uvicorn main:app --reload
```

### 5. Test the application

Open http://127.0.0.1:8000/docs in your browser.

Select `POST /summarize`, click **Try it out**, enter the meeting transcript, and click **Execute**.

## Example

### Input

```json
{
  "text": "اتفقنا نستخدم Firebase ونورة بتخلص الواجهات الخميس وجنى بتختبر النظام بس ما حددنا لها موعد."
}
```

### Output

```json
{
  "summary": "تم الاتفاق على استخدام Firebase. نورة ستنهي الواجهات يوم الخميس. جنى ستقوم باختبار النظام ولكن لم يتم تحديد موعد لها.",
  "decisions": [
    "استخدام Firebase"
  ],
  "tasks": [
    {
      "task": "إنهاء الواجهات",
      "assigned_to": "نورة",
      "deadline": "الخميس"
    },
    {
      "task": "اختبار النظام",
      "assigned_to": "جنى",
      "deadline": null
    }
  ],
  "next_meeting": null
}
```




## References

- [SDAIA Academy GitHub](https://github.com/SDAIAAcademy)
- [OpenRouter Documentation](https://openrouter.ai/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)