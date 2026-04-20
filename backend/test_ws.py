import asyncio
import websockets

async def test():
    uri = "ws://127.0.0.1:8000/ws/100"
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to backend!")
            # Receive one message
            msg = await websocket.recv()
            print(f"Received bytes: {len(msg)}")
    except Exception as e:
        print(f"Failed: {e}")

asyncio.run(test())
