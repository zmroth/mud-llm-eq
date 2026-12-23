import asyncio
import websockets
import json
import aioconsole

async def connect_mud():
    uri = "ws://localhost:8765"
    async with websockets.connect(uri) as websocket:
        # Handle receiving messages
        receive_task = asyncio.create_task(receive_messages(websocket))
        # Handle sending messages
        send_task = asyncio.create_task(send_messages(websocket))
        
        await asyncio.gather(receive_task, send_task)

async def receive_messages(websocket):
    try:
        while True:
            message = await websocket.recv()
            data = json.loads(message)
            
            if data["type"] == "system":
                print(f"\nSystem: {data['content']}")
            elif data["type"] == "broadcast":
                print(f"\n{data['content']}")
            elif data["type"] == "location":
                print(f"\n{data['content']}")
            elif data["type"] == "error":
                print(f"\nError: {data['content']}")
            else:
                print(f"\n{data['content']}")
    except websockets.exceptions.ConnectionClosed:
        print("\nDisconnected from server")

async def send_messages(websocket):
    try:
        while True:
            message = await aioconsole.ainput()
            await websocket.send(message)
    except websockets.exceptions.ConnectionClosed:
        pass

if __name__ == "__main__":
    try:
        asyncio.run(connect_mud())
    except KeyboardInterrupt:
        print("\nDisconnecting from server...")