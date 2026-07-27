"""FastAPI backend wrapper for JARVIS core modules.

Endpoints:
- POST /api/ask { prompt, use_history, use_reasoning }
- POST /api/stream { prompt }  (streams text/event-stream)
- GET  /api/memory/recent?limit=
- POST /api/code/generate { description, language }

This server expects the core/ directory to be present in the repository.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
import asyncio
import logging

# Import core modules
try:
    from core.ai_system import AISystem
    from core.coding_agent import CodingAgent
    from core.memory import MemoryManager
except Exception as e:
    logging.error(f"Failed to import core modules: {e}")
    # Allow server to start; endpoints will return helpful errors
    AISystem = None
    CodingAgent = None
    MemoryManager = None

app = FastAPI(title="JARVIS Backend API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    prompt: str
    use_history: bool = True
    use_reasoning: bool = False

class StreamRequest(BaseModel):
    prompt: str

class CodeGenerateRequest(BaseModel):
    description: str
    language: str = "python"

# Create singletons on startup
@app.on_event("startup")
async def startup_event():
    global ai_system, coding_agent, memory_manager
    ai_system = AISystem() if AISystem else None
    coding_agent = CodingAgent(ai_system) if (CodingAgent and ai_system) else None
    memory_manager = MemoryManager() if MemoryManager else None

@app.post("/api/ask")
async def api_ask(req: AskRequest):
    if not ai_system:
        raise HTTPException(status_code=500, detail="AI core not available on server")
    try:
        response = await ai_system.ask(req.prompt, use_history=req.use_history)
        return JSONResponse({"response": response})
    except Exception as e:
        logging.error(f"/api/ask error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/stream")
async def api_stream(req: StreamRequest):
    if not ai_system:
        raise HTTPException(status_code=500, detail="AI core not available on server")

    async def event_generator():
        try:
            async for chunk in ai_system.stream(req.prompt, use_history=True):
                # SSE style events
                yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"data: ERROR: {str(e)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/api/memory/recent")
async def api_memory_recent(limit: int = 10):
    if not memory_manager:
        raise HTTPException(status_code=500, detail="Memory manager not available")
    try:
        data = memory_manager.get_recent(limit=limit)
        return {"memories": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/code/generate")
async def api_code_generate(req: CodeGenerateRequest):
    if not coding_agent:
        raise HTTPException(status_code=500, detail="Coding agent not available")
    try:
        result = await coding_agent.generate_code(req.description, req.language)
        return result
    except Exception as e:
        logging.error(f"/api/code/generate error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}
