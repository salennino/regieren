from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Nakaturo na ito sa iyong local PC via Ngrok tunnel
LOCAL_GATEWAY = "https://undaunted-salon-obtuse.ngrok-free.dev"

@app.get("/")
@app.get("/api")
def home():
    return {"status": "online", "gateway": "Connected to Local FreeLLMAPI (31415)"}

@app.api_route("/{path_name:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_all(request: Request, path_name: str):
    url = f"{LOCAL_GATEWAY}/{path_name}"
    
    # Kopyahin ang request data
    headers = dict(request.headers)
    headers.pop("host", None)
    headers["ngrok-skip-browser-warning"] = "true"  # Para i-bypass ang ngrok warning page
    
    body = await request.body()
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            resp = await client.request(
                method=request.method,
                url=url,
                headers=headers,
                content=body,
                params=request.query_params
            )
            return Response(content=resp.content, status_code=resp.status_code, media_type=resp.headers.get("content-type"))
        except Exception as e:
            return Response(content=f'{{"error": "Hindi ma-contact ang local PC mo. Siguraduhing bukas ang Ngrok at ang port 31415: {str(e)}"}}', status_code=502, media_type="application/json")
