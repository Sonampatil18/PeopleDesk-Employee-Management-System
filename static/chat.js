
document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    const messages = document.getElementById("chat-messages");

    if (!form || !input || !messages) {
        console.error("Chatbot HTML elements not found.");
        return;
    }

    const sendButton = form.querySelector("button[type='submit']");

    // Quick questions
    const quickQuestions = [
        "How many leave days do I have?",
        "What is my department?",
        "How can I check my salary?",
        "Tell me about attendance",
        "What are the holidays?"
    ];

    const quickContainer = document.createElement("div");
    quickContainer.className = "quick-questions";

    quickQuestions.forEach(function (question) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "quick-question";
        button.textContent = question;

        button.addEventListener("click", function () {
            sendMessage(question);
        });

        quickContainer.appendChild(button);
    });

    form.parentNode.insertBefore(quickContainer, form);

    // Display messages
    function addMessage(text, className) {
        const item = document.createElement("div");
        item.className = className;

        const messageText = document.createElement("div");
        messageText.textContent = text;

        const timestamp = document.createElement("small");
        timestamp.className = "chat-time";
        timestamp.textContent = new Date().toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit"
        });

        item.appendChild(messageText);
        item.appendChild(timestamp);
        messages.appendChild(item);

        messages.scrollTop = messages.scrollHeight;
    }

    // Send message to Flask
    async function sendMessage(message) {
        message = message.trim();

        if (!message) return;

        addMessage(message, "user-message");

        input.value = "";
        input.disabled = true;

        if (sendButton) sendButton.disabled = true;

        const typing = document.createElement("div");
        typing.className = "bot-message typing-message";
        typing.textContent = "HR Bot is typing...";
        messages.appendChild(typing);

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: message })
            });

            if (!response.ok) {
                throw new Error("Server error: " + response.status);
            }

            const data = await response.json();

            typing.remove();
            addMessage(data.reply || "Sorry, no reply received.", "bot-message");

        } catch (error) {
            typing.remove();

            addMessage(
                "Unable to connect to the HR Assistant. Please try again.",
                "bot-message"
            );

            console.error("Chatbot error:", error);

        } finally {
            input.disabled = false;

            if (sendButton) sendButton.disabled = false;

            input.focus();
        }
    }

    // Handle normal Send button
    form.addEventListener("submit", function (event) {
        event.preventDefault();
        sendMessage(input.value);
    });
});
