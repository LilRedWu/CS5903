# SpongeBob CLI Chatbot

An interactive SpongeBob-themed chatbot that talks to the Sooners AI `gemma3:4b` model via `https://ai.sooners.us/api/chat/completions`.

## Setup

1. **Python:** Install Python 3.9+.
2. **Dependencies:**  
   ```bash
   pip install -r requirements.txt
   ```
3. **Environment file:** Create `~/.soonerai.env` with:
   ```bash
   SOONERAI_API_KEY=your_api_key_here
   SOONERAI_BASE_URL=https://ai.sooners.us
   SOONERAI_MODEL=gemma3:4b
   ```
   Only the API key is required; the other entries show the defaults.

## Running the chatbot

```bash
python spongebob_cli.py
```

Type your message, press Enter, and SpongeBob will reply. Type `exit` (or press `Ctrl+D`) to quit. The script keeps a rolling history so SpongeBob remembers the conversation.

## Example transcript

```
Who lives in a pineapple? Type 'exit' or press Ctrl+D to leave the lagoon.
You: Hi SpongeBob!
SpongeBob: Hiya, best buddy! Ready to soak up some fun today under the sea?
You: What's the weather like in Bikini Bottom?
SpongeBob: It's krill-iciously sunny with a chance of bubble storms—perfect for jellyfishing!
You: Any advice for a Monday?
SpongeBob: Flip every Monday like a Krabby Patty—extra pep, extra smile, no kelp!
You: exit
SpongeBob: See ya later, jellyfisher!
```

## Troubleshooting

- `401/403`: Verify `SOONERAI_API_KEY` and confirm it’s active.
- `404` or connection errors: Confirm `SOONERAI_BASE_URL=https://ai.sooners.us` and the path `/api/chat/completions`.
- `Too many tokens`: The CLI trims old turns automatically, but you can shorten your messages if needed.

