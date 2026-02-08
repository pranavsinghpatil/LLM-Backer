import asyncio
import websockets
import uuid
import sys

async def test_session():
    session_id = str(uuid.uuid4())
    uri = f"ws://localhost:8000/ws/session/{session_id}"
    print(f"Connecting to {uri}...")
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected!")
            await websocket.send("Hello, are you there?")
            print("Message sent. Waiting for response...")
            
            full_response = ""
            while True:
                chunk = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                if chunk == "[DONE]":
                    break
                full_response += chunk
                print(chunk, end="", flush=True)
            
            print("\nTest passed!")
            print(f"Full response: {full_response}")
            sys.exit(0)
    except Exception as e:
        print(f"\nTest failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_session())
