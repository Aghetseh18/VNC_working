from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel
import httpx
from services.proxmox_client import proxmox_client

router = APIRouter()

class VMCreateRequest(BaseModel):
    name: str
    memory: int = 2048 # MB
    cores: int = 1
    # Optional: specify storage and disk size in GB for a primary disk
    storage: Optional[str] = None
    disk_size_gb: Optional[int] = None
    # Optional: clone from an existing template VMID instead of creating from scratch
    template_vmid: Optional[int] = None

@router.get("/")
async def list_vms():
    try:
        vms = await proxmox_client.get_vms()
        return {"data": vms}
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{vmid}/status")
async def get_vm_status(vmid: str):
    try:
        vm = await proxmox_client.get_vm_status(vmid)
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not vm:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"data": vm}

@router.post("/create")
async def create_vm(req: VMCreateRequest):
    try:
        vmid = await proxmox_client.create_vm(
            name=req.name,
            memory=req.memory,
            cores=req.cores,
            storage=req.storage,
            disk_size_gb=req.disk_size_gb,
            template_vmid=req.template_vmid,
        )
        return {"status": "success", "vmid": vmid}
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/{vmid}/start")
async def start_vm(vmid: str):
    try:
        success = await proxmox_client.start_vm(vmid)
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "started"}

@router.post("/{vmid}/stop")
async def stop_vm(vmid: str):
    try:
        success = await proxmox_client.stop_vm(vmid)
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "stopped"}
    
@router.post("/{vmid}/shutdown")
async def shutdown_vm(vmid: str):
    try:
        success = await proxmox_client.shutdown_vm(vmid)
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "shutdown"}

@router.post("/{vmid}/pause")
async def pause_vm(vmid: str):
    try:
        success = await proxmox_client.pause_vm(vmid)
    except httpx.HTTPStatusError as e:
        body = ""
        try:
            body = e.response.text if getattr(e, 'response', None) is not None else ""
        except Exception:
            body = "(unable to read proxmox response body)"
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e} - {body}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "paused"}

@router.post("/{vmid}/resume")
async def resume_vm(vmid: str):
    try:
        success = await proxmox_client.resume_vm(vmid)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "resumed"}

@router.post("/{vmid}/reboot")
async def reboot_vm(vmid: str):
    try:
        success = await proxmox_client.reboot_vm(vmid)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "rebooted"}

@router.delete("/{vmid}")
async def delete_vm(vmid: str):
    try:
        success = await proxmox_client.delete_vm(vmid)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

    if not success:
        raise HTTPException(status_code=404, detail="VM not found")
    return {"status": "deleted"}

@router.post("/{vmid}/ticket")
async def get_vnc_ticket(vmid: str):
    try:
        ticket_data = await proxmox_client.create_vnc_proxy(vmid)
        return {"data": ticket_data}
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Proxmox API error: {e}")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
