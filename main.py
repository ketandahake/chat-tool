from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import httpx
import json

app = FastAPI()

html = """
<!DOCTYPE html>
<html>
    <head>
        <title>Chat Testing Tool 🏥</title>
        <style>
            body { font-family: sans-serif; margin: 40px; }
            #chat { height: 300px; width: 400px; border: 1px solid #ccc; overflow-y: scroll; padding: 10px; margin-bottom: 10px; background-color: #f9f9f9; }
            .msg { margin: 5px 0; padding: 5px; border-radius: 5px; }
            .user { color: #fff; background-color: #007bff; text-align: right; margin-left: 20%; }
            .bot { color: #000; background-color: #e2e3e5; text-align: left; margin-right: 20%; }
            .system { color: gray; font-style: italic; text-align: center; font-size: 0.9em; }
        </style>
    </head>
    <body>
        <h1>Chat Testing Tool 🏥</h1>
        
        <div>
            <h3>1. Start Chat</h3>
            <label>Environment:</label><br>
            <select id="environment">
                <option value="SIT">SIT</option>
                <option value="OAT">OAT</option>
                <option value="MOCK">MOCK (Local WebSocket)</option>
            </select><br><br>
            <label>JSON Payload:</label><br>
            <textarea id="payload" rows="5" cols="50">{"user_id": "123", "context": "test"}</textarea><br>
            <button onclick="startChat()">Start Chat</button>
        </div>

        <div style="margin-top: 20px;">
            <h3>2. Chat Window</h3>
            <div id="chat"></div>
            <input type="text" id="messageText" autocomplete="off" style="width: 330px;" onkeypress="handleKeyPress(event)"/>
            <button onclick="sendMessage()">Send</button>
        </div>

        <script>
            let ws = null;

            async function startChat() {
                const payloadStr = document.getElementById("payload").value;
                const environment = document.getElementById("environment").value;
                let payloadObj = {};
                try {
                    payloadObj = JSON.parse(payloadStr);
                } catch (e) {
                    alert("Invalid JSON payload");
                    return;
                }

                try {
                    const response = await fetch("/start-chat", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ payload: payloadObj, environment: environment })
                    });

                    if (response.ok) {
                        const data = await response.json();
                        const wsUrl = data.websocket_url;
                        if (wsUrl) {
                            connectWebSocket(wsUrl);
                        } else {
                            alert("Start Chat API did not return a websocket_url");
                        }
                    } else {
                        const errorData = await response.json();
                        alert("Failed to start chat: " + errorData.detail);
                    }
                } catch (e) {
                    alert("Error: " + e.message);
                }
            }

            function connectWebSocket(url) {
                if (ws) ws.close();
                ws = new WebSocket(url);
                
                ws.onopen = function() {
                    appendMessage('system', 'Connected to WebSocket.');
                };
                
                ws.onmessage = function(event) {
                    try {
                        const data = JSON.parse(event.data);
                        appendMessage(data.sender || 'bot', data.message || event.data);
                    } catch (e) {
                        appendMessage('bot', event.data);
                    }
                };
                
                ws.onclose = function() {
                    appendMessage('system', 'WebSocket connection closed.');
                };
                
                ws.onerror = function(err) {
                    appendMessage('system', 'WebSocket error occurred.');
                };
            }

            function sendMessage() {
                const input = document.getElementById("messageText");
                if (ws && input.value) {
                    ws.send(input.value);
                    appendMessage('user', input.value);
                    input.value = '';
                } else if (!ws) {
                    alert("Please start the chat first.");
                }
            }
            
            function handleKeyPress(event) {
                if (event.key === "Enter") {
                    sendMessage();
                }
            }
            
            function appendMessage(sender, text) {
                const chat = document.getElementById('chat');
                const div = document.createElement('div');
                div.className = `msg ${sender}`;
                div.textContent = text;
                chat.appendChild(div);
                chat.scrollTop = chat.scrollHeight;
            }
        </script>
    </body>
</html>
"""

class ChatPayload(BaseModel):
    payload: dict
    environment: str = "MOCK"

ENV_URL_MAPPING = {
    "SIT": "http://sit-api.example.com/start-chat",
    "OAT": "http://oat-api.example.com/start-chat",
}

@app.get("/")
async def get():
    return HTMLResponse(html)

@app.post("/start-chat")
async def start_chat(chat_request: ChatPayload):
    try:
        if chat_request.environment not in ENV_URL_MAPPING:
            # Mock behavior: return the local websocket URL
            # Note: Hardcoded to localhost:8000 for simplicity in this tool
            return {"websocket_url": "ws://localhost:8000/ws/mock-chat"}
        
        api_url = ENV_URL_MAPPING[chat_request.environment]
        # Call the actual external API
        async with httpx.AsyncClient() as client:
             response = await client.post(api_url, json=chat_request.payload)
             response.raise_for_status()
             return response.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.websocket("/ws/mock-chat")
async def mock_chat_websocket(websocket: WebSocket):
    await websocket.accept()
    
    # 6. Agent connected automatically when the connection is established
    await websocket.send_text(json.dumps({"sender": "system", "message": "Agent has joined the chat."}))
    
    try:
        while True:
            # 7. User types in messages and sends
            data = await websocket.receive_text()
            
            # 8. Returns responses from the agent/bot
            await websocket.send_text(json.dumps({"sender": "bot", "message": f"Echo: {data}"}))
    except WebSocketDisconnect:
        pass
