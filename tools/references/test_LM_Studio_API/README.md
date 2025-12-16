# LM Studio API Test App

Simple test application to verify LM Studio API communication.

## Quick Start

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Configure (optional):**
   Edit `.env` file if your LM Studio server uses different settings:
   ```
   LM_STUDIO_URL=http://127.0.0.1:1234
   MODEL_NAME=google/gemma-3-27b:2
   ```

3. **Make sure LM Studio server is running:**
   - Open LM Studio
   - Go to Server tab
   - Click "Start Server"
   - Default port is 1234

4. **Run the test:**
   ```bash
   npm run test:ts
   ```

   Or with a custom message:
   ```bash
   npm run test:ts "Your custom message here"
   ```

## What it does

1. ✅ Tests connection to LM Studio server
2. ✅ Lists available models
3. ✅ Sends a chat completion request
4. ✅ Displays the response
5. ✅ Shows token usage statistics

## Expected Output

```
🚀 Testing LM Studio API Connection

Configuration:
  URL: http://127.0.0.1:1234
  Model: google/gemma-3-27b:2

🔍 Testing server connection...

✅ Server is reachable!
   Available models: 6

📋 Available models:
   1. google/gemma-3-27b:2 ⭐ (configured)
   2. qwen/qwen3-coder-30b
   ...

📤 Sending request...
   Message: "Hello! Can you help me?"

📥 Response received (1234ms)
   Status: 200 OK

✅ Success! Response data:
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "google/gemma-3-27b:2",
  "choices": [...]
}

💬 Assistant Response:
────────────────────────────────────────────────────────────
Hello! I'd be happy to help you...
────────────────────────────────────────────────────────────

📊 Token Usage:
   Prompt tokens: 10
   Completion tokens: 25
   Total tokens: 35
```

## Troubleshooting

### Connection Refused
- Make sure LM Studio server is running
- Check the port number matches
- Verify firewall isn't blocking the connection

### Model Not Found
- Check the model name in `.env`
- Verify the model is loaded in LM Studio
- Use one of the available models listed

### Slow Response
- Large models take longer to respond
- Check GPU acceleration settings in LM Studio
- Reduce `max_tokens` in the request

