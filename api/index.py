from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
from google import genai
from ddgs import DDGS
from upstash_redis import Redis

load_dotenv()

app = Flask(__name__, template_folder="../chat", static_folder="../fix")
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
redis = Redis(
    url=os.getenv("UPSTASH_REDIS_REST_URL"),
    token=os.getenv("UPSTASH_REDIS_REST_TOKEN")
)

MEMORY_KEY = "agent_memory"

def load_memory():
    data = redis.get(MEMORY_KEY)
    if data:
        return eval(data)
    return []

def save_memory(memory):
    redis.set(MEMORY_KEY, str(memory))

def search_web(query):
    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=3)
            if results:
                output = ""
                sources = []
                for r in results:
                    output += f"- {r['title']}: {r['body']}\n"
                    sources.append({"title": r['title'], "url": r['href']})
                return output, sources
            return "No results found.", []
    except Exception:
        return "Web search unavailable right now.", []

def think(question, memory):
    memory_context = "\n".join(memory) if memory else "No previous memory."
    search_results, sources = search_web(question)
    prompt = f"""You are a self-learning AI agent.

Your memory from previous interactions:
{memory_context}

Real-time web search results for this question:
{search_results}

Current question: {question}

Think step by step:
1. What do I already know about this from memory?
2. What do the web search results tell me?
3. What is the best answer combining memory and search results?
4. What should I remember for future questions?

Format your response as:
THOUGHT: your thinking process
ANSWER: your final answer
REMEMBER: what to store in memory
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text, sources

def parse_response(response):
    thought, answer, remember = "", "", ""
    current = None
    buffer = []
    for line in response.split("\n"):
        if line.startswith("THOUGHT:"):
            current = "thought"
            buffer = [line.replace("THOUGHT:", "").strip()]
        elif line.startswith("ANSWER:"):
            if current == "thought":
                thought = " ".join(buffer).strip()
            current = "answer"
            buffer = [line.replace("ANSWER:", "").strip()]
        elif line.startswith("REMEMBER:"):
            if current == "answer":
                answer = " ".join(buffer).strip()
            current = "remember"
            buffer = [line.replace("REMEMBER:", "").strip()]
        else:
            if current:
                buffer.append(line.strip())
    if current == "remember":
        remember = " ".join(buffer).strip()
    return thought, answer, remember

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        question = data.get("message", "")
        memory = load_memory()
        response, sources = think(question, memory)
        thought, answer, remember = parse_response(response)
        if remember:
            memory.append(f"Q: {question} -> {remember}")
            save_memory(memory)

        return jsonify({
            "thought": thought,
            "answer": answer,
            "memory": memory,
            "sources": sources
        })
    except Exception as e:
        return jsonify({
            "error": True,
            "message": "The agent is currently overloaded or facing an issue. Please try again in a moment."
        }), 500

@app.route("/clear_memory", methods=["POST"])
def clear_memory():
    save_memory([])
    return jsonify({"status": "cleared"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)