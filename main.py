import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, StringConstraints
from typing import Annotated
from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastmcp import Client, FastMCP
from pathlib import Path
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone
from fpdf import FPDF

load_dotenv()

project_dir = Path(__file__).resolve().parent
frontend_dir = project_dir / "frontend"
reports_dir = project_dir / "reports"
mcp = FastMCP("AI Meeting Assistant")

API_key = os.getenv("OPENROUTER_API_KEY")
Base_url = os.getenv("BASE_URL")
model_name = os.getenv("MODEL_NAME")


client = OpenAI(
    api_key=API_key,
    base_url=Base_url
)

# get the current date
def get_current_date() -> str:
    saudi_timezone = timezone(timedelta(hours=3))
    return datetime.now(saudi_timezone).strftime("%Y-%m-%d")

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_date",
            "description": "Get today's date in Saudi Arabia to document the meeting date.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

class Task(BaseModel):
    task: str
    assigned_to: str | None
    deadline: str | None

class MeetingSummary(BaseModel):
    meeting_date: str
    summary: str
    decisions: list[str]
    tasks: list[Task]
    next_meeting: str | None


schema = MeetingSummary.model_json_schema()



async def summarize(text, mcp_client):
    messages=[
        {
            "role": "system",
            "content": """Summarize the meeting transcript.
            Extract the decisions, tasks, assigned people,
            deadlines, and next meeting.
            Do not invent information.
            Use null for unknown values.
            Always respond in the same language as the transcript.
            Preserve technical terms as mentioned in the transcript.
            Never infer task deadlines from the project's delivery date.
            Use null if the task deadline or the person's identity
            is not explicitly known.
            Use get_current_date to obtain the meeting date.
            Keep deadlines and next meeting details as mentioned
            in the transcript without calculating dates."""
        },
        {"role": "user", "content": text}]

    response = await run_in_threadpool(
        client.chat.completions.create,
        model=model_name,
        tools=tools,
        messages=[
            {"role": "user", "content": "Call get_current_date to get today's date in Saudi Arabia."}
        ],
        tool_choice={
            "type": "function",
            "function": {"name": "get_current_date"}
        },
        extra_body={
            "provider": {
                "require_parameters": True
            }
        }
    )

    message= response.choices[0].message
    print("Tool calls:", message.tool_calls, flush=True)

    messages.append(message)

    if not message.tool_calls:
        raise ValueError("Date tool was not called.")
    tool_result = None
    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_current_date":
            if tool_result is None:
                date_response = await mcp_client.call_tool("get_current_date", {})
                tool_result = date_response.data
            print("Tool called:", tool_call.function.name, flush=True)
            print("Tool result:", tool_result, flush=True)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result
            })

    if tool_result is None:
        raise ValueError("Date tool was not called.")

    response = await run_in_threadpool(
        client.chat.completions.create,
        model=model_name,
        messages=messages,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "MeetingSummary",
                "strict": True,
                "schema": schema
            }
        },
        extra_body={"provider": {"require_parameters": True}},
    )
    output = response.choices[0].message.content
    result = MeetingSummary.model_validate_json(output)
    result.meeting_date = tool_result

    return result

#to generate a pdf with the summary
def generate_pdf(result: MeetingSummary) -> str:
    pdf = FPDF()
    pdf.add_page()

    # Font settings
    pdf.add_font("DejaVu", fname=str(project_dir / "assets" / "DejaVuSans.ttf"))
    pdf.set_font("DejaVu", size=12)
    pdf.set_text_shaping(True)

    # Report title
    pdf.set_font("DejaVu", size=20)
    pdf.cell(0, 15, "Meeting Report", align="C",
             new_x="LMARGIN", new_y="NEXT")

    # Meeting date
    pdf.set_font("DejaVu", size=12)
    pdf.cell(0, 10, f"Meeting Date: {result.meeting_date}",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Summary
    pdf.set_font("DejaVu", size=16)
    pdf.cell(0, 10, "Summary", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("DejaVu", size=12)
    pdf.multi_cell(0, 8, result.summary,
                   new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Decisions
    pdf.set_font("DejaVu", size=16)
    pdf.cell(0, 10, "Decisions", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("DejaVu", size=12)

    if result.decisions:
        for decision in result.decisions:
            pdf.multi_cell(0, 8, f"- {decision}",
                           new_x="LMARGIN", new_y="NEXT")
    else:
        pdf.multi_cell(0, 8, "No decisions mentioned.",
                       new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)

    # Tasks
    pdf.set_font("DejaVu", size=16)
    pdf.cell(0, 10, "Tasks", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("DejaVu", size=12)

    if result.tasks:
        for task in result.tasks:
            pdf.multi_cell(0, 8, f"Task: {task.task}",
                           new_x="LMARGIN", new_y="NEXT")

            pdf.multi_cell(0, 8, f"Assigned to: {task.assigned_to or 'Not specified'}",
                           new_x="LMARGIN", new_y="NEXT")

            pdf.multi_cell(0, 8, f"Deadline: {task.deadline or 'Not specified'}",
                           new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)
    else:
        pdf.multi_cell(0, 8, "No tasks mentioned.",
                       new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)

    # Next meeting
    pdf.set_font("DejaVu", size=16)
    pdf.cell(0, 10, "Next Meeting", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("DejaVu", size=12)
    pdf.multi_cell(0, 8, result.next_meeting or "Not specified",
                   new_x="LMARGIN", new_y="NEXT")

    # Save the PDF with a unique ID for this request.
    report_id = uuid4().hex
    reports_dir.mkdir(exist_ok=True)
    pdf.output(str(reports_dir / f"meeting_report_{report_id}.pdf"))
    return report_id


mcp.tool(get_current_date)
mcp.tool(generate_pdf)
mcp_app = mcp.http_app(path="/")
app = FastAPI(lifespan=mcp_app.lifespan)
app.mount("/mcp", mcp_app)
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(frontend_dir / "index.html")


@app.get("/reports/{report_id}")
def download_report(report_id: UUID):
    path = reports_dir / f"meeting_report_{report_id.hex}.pdf"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Meeting report not found.")
    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
        headers={"Cache-Control": "no-store"},
    )


class summarizationRequest(BaseModel):
    text: Annotated[str, StringConstraints(
        strip_whitespace=True,
        min_length=1
    )]

class SummaryResponse(MeetingSummary):
    pdf_download_url: str


@app.post("/summarize")
async def summarize_text(request: summarizationRequest) -> SummaryResponse:
    try:
        async with Client(mcp) as mcp_client:
            result = await summarize(request.text, mcp_client)
            report = await mcp_client.call_tool("generate_pdf", {"result": result.model_dump()})

        return SummaryResponse(
            **result.model_dump(),
            pdf_download_url=f"/reports/{report.data}",
        )

    except Exception as e:
        print("Error:", e)
        raise HTTPException(
            status_code=500,
            detail="Meeting summarization failed."
        )
