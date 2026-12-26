document.addEventListener("DOMContentLoaded", () => {
    const chatBox = document.getElementById("chat-box");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const clearBtn = document.getElementById("clear-btn");
    const memoryList = document.getElementById("memory-list");

    function addMessage(text, sender) {
        const msg = document.createElement("div");
        msg.className = `message ${sender === "user" ? "user-msg" : "agent-msg"}`;
        const formatted = text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
        msg.innerHTML = formatted;
        chatBox.appendChild(msg);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function addThought(thought) {
        const box = document.createElement("div");
        box.className = "thought-box";
        box.textContent = "Thought process: " + thought;
        chatBox.appendChild(box);
    }

    function updateMemory(memory) {
        memoryList.innerHTML = "";
        memory.forEach((m, i) => {
            const div = document.createElement("div");
            div.textContent = `${i + 1}. ${m}`;
            memoryList.appendChild(div);
        });
    }

    async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    addMessage(message, "user");
    userInput.value = "";

    const thinkingBox = document.createElement("div");
    thinkingBox.className = "thought-box";
    thinkingBox.id = "thinking-indicator";
    thinkingBox.textContent = "Agent is thinking...";
    chatBox.appendChild(thinkingBox);
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const data = await response.json();

        document.getElementById("thinking-indicator").remove();

        if (data.error) {
            addMessage(data.message, "agent");
            return;
        }

        addThought(data.thought);
        addMessage(data.answer, "agent");
        addSources(data.sources);
        updateMemory(data.memory);
    } catch (err) {
        document.getElementById("thinking-indicator").remove();
        addMessage("Connection issue — please check your internet and try again.", "agent");
    }
}
    function addSources(sources) {
        if (!sources || sources.length === 0) return;
        const sourceBox = document.createElement("div");
        sourceBox.className = "sources-box";
        sourceBox.innerHTML = "Sources: " + sources.map(s => 
        `<a href="${s.url}" target="_blank">${s.title}</a>`
    ).join(" · ");
    chatBox.appendChild(sourceBox);
    chatBox.scrollTop = chatBox.scrollHeight;
    }

    sendBtn.addEventListener("click", sendMessage);
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });

    clearBtn.addEventListener("click", async () => {
        await fetch("/clear_memory", { method: "POST" });
        memoryList.innerHTML = "";
    });
});