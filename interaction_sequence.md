# Chat Testing Tool 🏥

**Chat Testing Tool** enables developers, testers and any stakeholder to test bot and agent interactions pretending to be a customer on a chat platform

## Flow sequence

1. A user can select from a list of environments dropdown to run the test in which can have values SIT, OAT
2. The environments on the UI are mapped to different start chat urls in the backend
3. A user pastes a json string in free text UI and clicks on the start chat button
4. The json string is passed as a payload to a start chat API depending on the environment selected in step 2 which returns a websocket url
5. A websocket connection is established on the returned url
6. An agent or bot gets connected automatically when the websocket connection is established
7. The user can type in messages in a free text box and send
8. The UI is able to render the responses received from the agent or bot