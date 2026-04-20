import asyncio
import httpx
from core.config import settings


class ProxmoxClient:
    def __init__(self):
        self.base_url = f"https://{settings.PROXMOX_HOST}:8006/api2/json"
        # Use configured node name
        self.node = getattr(settings, "PROXMOX_NODE", "pve1")
        # Format for Proxmox Auth Header
        token_str = f"PVEAPIToken={settings.PROXMOX_USER}!{settings.PROXMOX_TOKEN_NAME}={settings.PROXMOX_TOKEN_VALUE}"
        self.headers = {"Authorization": token_str}
        
    async def get_vms(self):
        # Disable SSL verification if using default self-signed certs
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.get(
                f"{self.base_url}/nodes/{self.node}/qemu",
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json().get('data', [])

    async def create_vnc_proxy(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(
                f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/vncproxy",
                headers=self.headers,
                data={"websocket": 1}
            )
            resp.raise_for_status()
            return resp.json().get('data')

    async def get_vm_status(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.get(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/current", headers=self.headers)
            resp.raise_for_status()
            return resp.json().get('data')

    async def create_vm(self, name: str, memory: int = 2048, cores: int = 1, storage: str = None, disk_size_gb: int = None, template_vmid: int = None):
        # If template_vmid provided, consider clone flow (not implemented here)
        # Build payload, but Proxmox may require an explicit vmid; fetch nextid and include it
        async with httpx.AsyncClient(verify=False) as client:
            # Get next available VMID from cluster
            nextid = None
            try:
                resp_next = await client.get(f"{self.base_url}/cluster/nextid", headers=self.headers)
                resp_next.raise_for_status()
                nextid = resp_next.json().get('data')
            except Exception:
                nextid = None

            payload = {
                'name': name,
                'memory': memory,
                'cores': cores,
            }

            if nextid:
                payload['vmid'] = nextid

            # Add disk parameter if storage and size given
            if storage and disk_size_gb:
                # use scsi0 by default
                payload['scsi0'] = f"{storage}:{disk_size_gb}"

            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu", headers=self.headers, data=payload)
            resp.raise_for_status()
            upid = resp.json().get('data')

        # Wait for task completion and then try to find the new VM by vmid or name
        if not upid:
            raise RuntimeError("Proxmox did not return a task id for VM creation")

        finished = await self._wait_for_task(upid)
        if not finished:
            raise RuntimeError("VM creation task did not finish successfully")

        # If we set vmid from nextid, return it
        if nextid:
            return nextid

        # Fallback: find VM by name
        vms = await self.get_vms()
        for vm in vms:
            if vm.get('name') == name:
                return vm.get('vmid')

        return upid

    async def start_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/start", headers=self.headers)
            resp.raise_for_status()
            return True

    async def stop_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/stop", headers=self.headers)
            resp.raise_for_status()
            return True

    async def shutdown_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/shutdown", headers=self.headers)
            resp.raise_for_status()
            return True

    async def pause_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/suspend", headers=self.headers)
            resp.raise_for_status()
            return True

    async def resume_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/resume", headers=self.headers)
            resp.raise_for_status()
            return True

    async def reboot_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.post(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}/status/reboot", headers=self.headers)
            resp.raise_for_status()
            return True

    async def delete_vm(self, vmid: str):
        async with httpx.AsyncClient(verify=False) as client:
            resp = await client.delete(f"{self.base_url}/nodes/{self.node}/qemu/{vmid}", headers=self.headers)
            resp.raise_for_status()
            return True

    async def _wait_for_task(self, upid: str, timeout: int = 60, interval: float = 1.0) -> bool:
        # Poll task status until it finishes or times out
        elapsed = 0
        async with httpx.AsyncClient(verify=False) as client:
            while elapsed < timeout:
                try:
                    resp = await client.get(f"{self.base_url}/nodes/{self.node}/tasks/{upid}/status", headers=self.headers)
                    resp.raise_for_status()
                except Exception:
                    await asyncio.sleep(interval)
                    elapsed += interval
                    continue

                data = resp.json().get('data', {})
                # 'exitstatus' is present when finished; 'OK' means success
                exitstatus = data.get('exitstatus')
                if exitstatus is not None:
                    return exitstatus == 'OK'

                await asyncio.sleep(interval)
                elapsed += interval

        return False


# Module-level client instance used by routes
proxmox_client = ProxmoxClient()