# Connecting to Proxmox VE

This project currently uses a mocked backend to simulate VM actions and the WebSocket endpoints. When you are ready to connect to your real Proxmox VE server, follow these steps to securely set up the integration.

## 1. Create a Proxmox API Token

It is highly recommended to use an API token instead of your root password.
1. Log into your Proxmox VE Web Interface.
2. Go to **Datacenter** -> **Permissions** -> **API Tokens**.
3. Create a new token for your user (e.g., `root@pam` or a newly created restricted user).
4. Uncheck **Privilege Separation** if you want the token to inherit the user's permissions, or explicitly grant the token the `PVEVMAdmin` and `PVESysAdmin` roles on the `/vms` and `/nodes` paths.
5. Save the **Token ID** (e.g., `root@pam!my_token`) and **Token Secret** (a UUID).

## 2. Update Backend Configuration

Modify `backend/core/config.py` (or create a `.env` file) to point to your real Proxmox VE instance.

```python
PROXMOX_HOST = "192.168.1.100" # Your Proxmox IP or Hostname
PROXMOX_USER = "root@pam"
PROXMOX_TOKEN_NAME = "my_token"
PROXMOX_TOKEN_VALUE = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
```

## 3. Implement `httpx` Real Proxmox Client

In `backend/services/proxmox_client.py`, replace the mocked data with real HTTP calls using `httpx`.

```python
import httpx
from core.config import settings

class ProxmoxClient:
    def __init__(self):
        self.base_url = f"https://{settings.PROXMOX_HOST}:8006/api2/json"
        
        # Format for Proxmox Auth Header
        token_str = f"PVEAPIToken={settings.PROXMOX_USER}!{settings.PROXMOX_TOKEN_NAME}={settings.PROXMOX_TOKEN_VALUE}"
        self.headers = {"Authorization": token_str}
        
    async def get_vms(self):
        # Disable SSL verification if using default self-signed certs
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.get(
                f"{self.base_url}/nodes/pve1/qemu", 
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()['data']
```
*Note: Ensure you replace `pve` in `/nodes/pve/qemu` with your actual node name if it differs.*

## 4. Implement the VNC WebSocket Proxy

In `backend/api/routes/vnc.py`, to connect noVNC to Proxmox, you must implement a byte-forwarding proxy.

1. Call `POST /nodes/{node}/qemu/{vmid}/vncproxy` via the REST API to receive a `ticket` and the VNC `port`.
2. Open a WebSocket connection from the FastAPI backend to Proxmox using the returned data:
   `wss://{HOST}:8006/api2/json/nodes/{node}/qemu/{vmid}/vncwebsocket?port={port}&vncticket={ticket}`
3. Proxy the bytes securely. *Never expose the ticket directly to the React frontend.*

```python
# Pseudo-implementation using `websockets` library in backend:
import websockets

async def vnc_proxy(websocket: WebSocket, vmid: str):
    await websocket.accept()
    
    # 1. Get ticket and port from Proxmox REST API
    vnc_info = await get_vnc_proxy_info(vmid) 
    
    # 2. Connect to Proxmox WS
    proxmox_ws_url = f"wss://{PROXMOX_HOST}:8006/api2/json/nodes/pve1/qemu/{vmid}/vncwebsocket?port={vnc_info['port']}&vncticket={vnc_info['ticket']}"
    
    async with websockets.connect(proxmox_ws_url, ssl=False) as proxmox_ws:
        # 3. Create a forwarding loop
        async def forward_to_client():
            while True:
                data = await proxmox_ws.recv()
                await websocket.send_bytes(data)
                
        async def forward_to_proxmox():
            while True:
                data = await websocket.receive_bytes()
                await proxmox_ws.send(data)

        await asyncio.gather(forward_to_client(), forward_to_proxmox())
```

Once this architecture is properly placed, your React frontend's noVNC client will seamlessly render the VM screens without requiring the client to have direct Proxmox access.
