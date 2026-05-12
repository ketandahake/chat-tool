# Chat Testing Tool 🏥

This project implements the backend and frontend for the Chat Testing Tool as specified in `interaction_sequence.md`.

## Features
1. A free-text UI to input a JSON string.
2. A backend endpoint (`/start-chat`) that forwards the payload to an API URL (or mocks the behavior) and returns a WebSocket URL.
3. Establishing a WebSocket connection to the returned URL.
4. Auto-connect notification from the agent/system.
5. Sending messages via a free-text input box.
6. Rendering received messages in the UI.

## Setup and Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   uvicorn main:app --reload
   ```
3. Open a web browser and go to `http://localhost:8000`.

## Testing
- Ensure the API URL field is left empty to test with the mock WebSocket server.
- Input any valid JSON payload and click "Start Chat".
- You will see the WebSocket connection established and an "Agent has joined the chat." message.
- Send messages and see the bot's echoed responses.
