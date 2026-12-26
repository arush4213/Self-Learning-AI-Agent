# Self-Learning AI Agent

An AI assistant built in Python using Google's Gemini API, with persistent memory (supposed to get smarter the more you talk to it). Started as a simple terminal script, broke about 15 times from version conflicts, got rebuilt from scratch, then rebuilt AGAIN when I decided streamlit wasn't "serious" enough and moved the whole thing to Flask + Vercel.

<img width="2880" height="1532" alt="image" src="https://github.com/user-attachments/assets/2866c970-8516-4feb-9df8-b41f6b72e019" />

## Features

1. **Step-by-step reasoning** - The agent actually shows its thought process before answering.
2. **Real-time web search** - Pulls live results via DuckDuckGo instead of pretending it knows everything from memory alone.
3. **Source citations** - Shows clickable links to where it actually got the info.
4. **Persistent memory** - Remembers what you've discussed across sessions using Redis.
5. **Clear Memory button** - For when the agent remembers something you'd rather it forgot.
6. **Loading indicator** - "Agent is thinking..." so you know it's working.
7. **Error handling** - If the API fails or the internet dies, it tells you.
8. **Custom dark UI** - Editorial-style interface, a lil grainy texture background, serif headings, built from scratch.

## How to use

1. Clone or download this repository.
2. Add your own Gemini API key and Upstash Redis credentials to a `.env` file (or Vercel's environment variables if deploying).
3. Install dependencies from `requirements.txt`.
4. Run `python api/index.py` locally, or just visit the live deployed link.
5. Ask it something. Watch it think. Judge its reasoning. Repeat.

## Primary files

* `api/index.py` - Flask backend. This is the brain — handles Gemini calls, web search, memory (Redis), and all the routes.
* `chat/index.html` - Main page structure, the actual chat interface.
* `fix/style.css` - All the styling.
* `fix/script.js` - Handles sending messages, displaying the thought process, sources, memory updates, and error states.
* `vercel.json` - Tells Vercel this is a Python app.
* `requirements.txt` - Python packages needed.
* `README.md` - You're reading IT.

## Known rough edges

* Memory occasionally duplicates entries if Gemini repeats the question in its own REMEMBER output (mostly harmless).
* Web search can rate-limit if you fire questions too fast.
* No persona/specialization built in on purpose.

## Notes

Personal project (can msg me ideas & bug reports)

1. Fork the repository
2. Create a branch
3. Make your improvement
4. Open a pull request

## License

MIT License: `LICENSE`

## AI declaration

AI was used for debugging. Used copilot to debug package version conflicts between LangChain and Google's Gemini SDK.
