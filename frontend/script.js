const form = document.querySelector("#summary-form");
const transcript = document.querySelector("#transcript");
const button = form.querySelector("button");
const loading = document.querySelector("#loading");
const error = document.querySelector("#error");
const results = document.querySelector("#results");
const download = document.querySelector("#download");

function textElement(tag, text) {
  const element = document.createElement(tag);
  element.textContent = text;
  element.dir = "auto";
  return element;
}

function renderSummary(result) {
  const date = document.querySelector("#meeting-date");
  date.dateTime = result.meeting_date;
  date.textContent = result.meeting_date;
  document.querySelector("#summary").textContent = result.summary;
  document.querySelector("#next-meeting").textContent = result.next_meeting ?? "Not specified";

  const decisions = result.decisions.length ? result.decisions : ["No decisions mentioned."];
  document.querySelector("#decisions").replaceChildren(
    ...decisions.map(decision => textElement("li", decision))
  );

  const tasks = result.tasks.map(task => {
    const item = document.createElement("li");
    const details = document.createElement("dl");
    const assignee = document.createElement("div");
    assignee.append(
      textElement("dt", "Assigned to"),
      textElement("dd", task.assigned_to ?? "Not specified")
    );
    const deadline = document.createElement("div");
    deadline.append(
      textElement("dt", "Deadline"),
      textElement("dd", task.deadline ?? "Not specified")
    );
    details.append(assignee, deadline);
    item.append(textElement("p", task.task), details);
    return item;
  });
  document.querySelector("#tasks").replaceChildren(
    ...(tasks.length ? tasks : [textElement("li", "No tasks mentioned.")])
  );

  download.href = result.pdf_download_url;
  results.hidden = false;
  document.querySelector("#result-title").focus();
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  const text = transcript.value.trim();
  error.hidden = true;
  results.hidden = true;
  download.removeAttribute("href");

  if (!text) {
    error.textContent = "Enter a meeting transcript.";
    error.hidden = false;
    transcript.focus();
    return;
  }

  button.disabled = true;
  loading.hidden = false;

  try {
    const response = await fetch("/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(
        typeof result.detail === "string" ? result.detail : "Check the transcript and try again."
      );
    }
    renderSummary(result);
  } catch (failure) {
    error.textContent = failure instanceof TypeError || failure instanceof SyntaxError
      ? "Could not reach the summary service. Try again."
      : failure.message;
    error.hidden = false;
  } finally {
    button.disabled = false;
    loading.hidden = true;
  }
});
