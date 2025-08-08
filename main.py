from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

# Holds the simple chat logic
def get_bot_response(user_message: str) -> str:
    """A very simple rule-based bot response logic."""
    lower_message = user_message.lower()
    if "hello" in lower_message:
        return "Hello! How can I help you today?"
    elif "help" in lower_message:
        return "This is a simple demo bot. Just type something!"
    elif "bye" in lower_message:
        return "Goodbye! Have a great day."
    else:
        return f"I received your message: '{user_message}'"

class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """API endpoint to receive user messages and return bot responses."""
    response = get_bot_response(request.message)
    return {"response": response}

# Mount the 'static' directory to serve the HTML file
app.mount("/static", StaticFiles(directory="C:/Users/mayum/recruitment_app/static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serves the main HTML page."""
    try:
        with open("C:/Users/mayum/recruitment_app/static/index.html") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Error: index.html not found</h1>", status_code=404)
