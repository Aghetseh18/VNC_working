import asyncio
import urllib.parse
import websockets
import ssl
from fastapi import WebSocket, APIRouter, WebSocketDisconnect
from core.config import settings
from services.proxmox_client import ProxmoxClient
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/{vmid}")
async def vnc_proxy(websocket: WebSocket, vmid: str):
    # Accept with binary subprotocol
    await websocket.accept(subprotocol="binary")
    logger.info(f"WebSocket accepted for VM {vmid}")
    
    # Send a test message to client to confirm connection
    await websocket.send_text(json.dumps({"type": "connection", "status": "established"}))
    
    try:
        # 1. Get ticket and port from Proxmox REST API
        client = ProxmoxClient()
        vnc_info = await client.create_vnc_proxy(vmid)
        logger.info(f"Got VNC info for VM {vmid}: port={vnc_info.get('port')}, ticket length={len(vnc_info.get('ticket', ''))}")
        
        # 2. Connect to Proxmox WS
        encoded_ticket = urllib.parse.quote(vnc_info['ticket'])
        proxmox_ws_url = f"wss://{settings.PROXMOX_HOST}:8006/api2/json/nodes/{settings.PROXMOX_NODE}/qemu/{vmid}/vncwebsocket?port={vnc_info['port']}&vncticket={encoded_ticket}"
        logger.info(f"Connecting to Proxmox VNC websocket for VM {vmid}")
        logger.info(f"URL: {proxmox_ws_url}")
        
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        # Add timeout for connection
        async with websockets.connect(
            proxmox_ws_url, 
            ssl=ssl_context, 
            additional_headers=client.headers,
            close_timeout=5,
            ping_interval=20,
            ping_timeout=60
        ) as proxmox_ws:
            logger.info(f"Connected to Proxmox VNC for VM {vmid}")
            
            # Send initial RFB handshake data from Proxmox to client
            # First, receive the RFB protocol version from Proxmox
            try:
                # Wait for initial RFB handshake from Proxmox
                rfb_version = await asyncio.wait_for(proxmox_ws.recv(), timeout=5.0)
                logger.info(f"Received RFB version from Proxmox: {len(rfb_version)} bytes")
                logger.debug(f"RFB version hex: {rfb_version[:20].hex()}")
                await websocket.send_bytes(rfb_version)
                logger.info("Forwarded RFB version to client")
            except asyncio.TimeoutError:
                logger.error("Timeout waiting for RFB version from Proxmox")
                await websocket.close(code=1011, reason="Timeout waiting for VNC server")
                return
            
            # Create forwarding tasks with logging
            message_count = 0
            
            async def forward_to_client():
                nonlocal message_count
                try:
                    while True:
                        data = await proxmox_ws.recv()
                        message_count += 1
                        logger.debug(f"Proxmox -> Client: {len(data)} bytes (msg #{message_count})")
                        if message_count <= 5:  # Log first few messages
                            logger.info(f"Message #{message_count} from Proxmox: {len(data)} bytes, first 20 bytes: {data[:20].hex() if data else 'empty'}")
                        await websocket.send_bytes(data)
                except websockets.exceptions.ConnectionClosed as e:
                    logger.info(f"Proxmox connection closed for VM {vmid}: {e}")
                except Exception as e:
                    logger.error(f"Error forwarding to client for VM {vmid}: {e}", exc_info=True)
                    
            async def forward_to_proxmox():
                nonlocal message_count
                try:
                    while True:
                        data = await websocket.receive_bytes()
                        message_count += 1
                        logger.debug(f"Client -> Proxmox: {len(data)} bytes (msg #{message_count})")
                        if message_count <= 5:  # Log first few messages
                            logger.info(f"Message #{message_count} from Client: {len(data)} bytes, first 20 bytes: {data[:20].hex() if data else 'empty'}")
                        await proxmox_ws.send(data)
                except WebSocketDisconnect:
                    logger.info(f"Client websocket disconnected for VM {vmid}")
                except Exception as e:
                    logger.error(f"Error forwarding to Proxmox for VM {vmid}: {e}", exc_info=True)
            
            # Run both forwarding tasks
            await asyncio.gather(forward_to_client(), forward_to_proxmox())
            
    except websockets.exceptions.InvalidStatusCode as e:
        logger.error(f"Invalid status code connecting to Proxmox for VM {vmid}: {e}")
        await websocket.close(code=1011, reason=f"Proxmox connection failed: {e}")
    except Exception as e:
        logger.error(f"VNC Proxy error for VM {vmid}: {e}", exc_info=True)
        try:
            await websocket.close(code=1011, reason=str(e))
        except:
            pass