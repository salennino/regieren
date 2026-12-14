from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI()

# I-enable ang CORS para gumana sa lahat ng app/website
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BACKEND_API = "https://text.pollinations.ai/openai"

@app.get("/")
def home():
    return {"status": "online", "gateway": "FreeLLM Vercel Gateway Active"}

@app.get("/v1/models")
async def get_models():
    return {
        "object": "list",
        "data": [
            {"id": "openai", "object": "model", "owned_by": "openai"},
            {"id": "gpt-4o", "object": "model", "owned_by": "openai"},
            {"id": "gpt-4o-mini", "object": "model", "owned_by": "openai"},
            {"id": "claude", "object": "model", "owned_by": "anthropic"},
            {"id": "gemini", "object": "model", "owned_by": "google"},
            {"id": "mistral", "object": "model", "owned_by": "mistralai"},
            {"id": "deepseek", "object": "model", "owned_by": "deepseek"}
        ]
    }

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    
    # I-map ang common model names para compatible
    model = body.get("model", "openai")
    if "claude" in model:
        body["model"] = "claude"
    elif "gemini" in model:
        body["model"] = "gemini"
    elif "deepseek" in model:
        body["model"] = "deepseek"
    else:
        body["model"] = "openai"

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{BACKEND_API}/chat/completions",
            json=body,
            headers={"Content-Type": "application/json"}
        )
        return Response(content=resp.content, status_code=resp.status_code, media_type="application/json")
