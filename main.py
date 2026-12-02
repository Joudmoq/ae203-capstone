import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, StringConstraints
from typing import Annotated
from fastapi import FastAPI, HTTPException



load_dotenv()

API_key = os.getenv("OPENROUTER_API_KEY")
Base_url = os.getenv("BASE_URL")
model_name = os.getenv("MODEL_NAME")


client = OpenAI(
    api_key=API_key,
    base_url=Base_url
)




class Task(BaseModel):
    task: str
    assigned_to: str | None
    deadline: str | None

class MeetingSummary(BaseModel):
    summary: str
    decisions: list[str]
    tasks: list[Task]
    next_meeting: str | None


schema = MeetingSummary.model_json_schema()


def summarize(text):
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": """Summarize the meeting transcript. Extract the decisions, tasks, assigned people, deadlines, and next meeting. Do not invent information. Use null for unknown values. Be precise and Always  respond in the same language as the transcript, even if it contains English technical terms.
                Preserve technical terms as mentioned in the transcript.
                Never infer task deadlines from the project's delivery date.
                Use null if the task deadline or the person's identity is not explicitly known."""},
            {"role": "user", "content": text}],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "MeetingSummary",
                "strict": True,
                "schema": schema,
            }
        }
    )

    output= response.choices[0].message.content
    result = MeetingSummary.model_validate_json(output)

    return result


#-------------------------connect to fastAPI
app = FastAPI()

class summarizationRequest(BaseModel):
    text: Annotated[str, StringConstraints(
        strip_whitespace=True,
        min_length=1
    )]

@app.post("/summarize")
def summarize_text(request: summarizationRequest):
    try:
        return summarize(request.text)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Meeting summarization failed.."
        )