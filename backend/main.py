import asyncio
from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
import os
from fastapi.middleware.cors import CORSMiddleware
from api.routes import vms, vnc

app = FastAPI(title="VM Management Platform")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vms.router, prefix="/vm", tags=["Virtual Machines"])
app.include_router(vnc.router, prefix="/ws", tags=["VNC WebSockets"])

@app.get("/")
def read_root():
    return {"status": "ok", "message": "VM Management API is running."}


@app.get("/openapi.yaml", include_in_schema=False)
def openapi_yaml():
    # Serve the prewritten OpenAPI YAML spec if present, otherwise fallback to JSON
    spec_path = os.path.join(os.path.dirname(__file__), "openapi.yaml")
    if os.path.exists(spec_path):
        return FileResponse(spec_path, media_type="application/yaml")
    return RedirectResponse(url="/openapi.json")


@app.get("/swagger", include_in_schema=False)
def swagger_redirect():
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
