
# OnlyFans Chatbot Flow (Dijkstra + GPT Integration)

This module powers a revenue-optimized chatbot conversation flow for platforms like OnlyFans using **Dijkstra’s algorithm** and **GPT-based AI replies**.

---

## Folder Structure

```
/backend/graph/
├── onlyfans_chat_flow.json      # Flow design: weighted nodes with chat actions
├── dijkstra_router.py           # Path optimizer using Dijkstra’s algorithm
└── chat_controller.py           # Combines GPT + flow + mirroring for live chat
```

---

## How It Works

### Step 1: Dijkstra Finds the Best Chat Path
`dijkstra_router.py` computes the **most profitable path** through the conversation flow using weights.

Run with:
```bash
python dijkstra_router.py
```

---

### Step 2: GPT Handles Human-like Replies
`chat_controller.py` uses OpenAI to reply with seductive text aligned to the Dijkstra node.

Run with:
```bash
python chat_controller.py
```

 It also mirrors phrases like:
- “red wine”
- “dogs”
- “football team”

Using intelligent `mirror_phrases` from `onlyfans_chat_flow.json`.

---

## API Key Setup

Place your OpenAI API key in:

```
/config/api_keys.env
```

With this format:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## Requirements

- Python 3.8+
- `openai`
- `python-dotenv`

Install:
```bash
pip install openai python-dotenv
```

---

##  What’s Inside

| File                  | Purpose                            |
|-----------------------|------------------------------------|
| `onlyfans_chat_flow.json` | Conversation node flow           |
| `dijkstra_router.py`     | Dijkstra-based optimal path logic |
| `chat_controller.py`     | GPT + routing + mirroring logic  |

---

##  Note

This version uses **OpenAI** temporarily until DeepSeek API key is refreshed.

---

##  Status

All components are tested and working.  
Ready for integration with persona bots or monetization scoring logic (per client roadmap).

