const otherUserId = JSON.parse(document.getElementById("other-user-id").textContent);
const currentUserId = JSON.parse(document.getElementById("current-user-id").textContent);
const chatLog = document.getElementById("chat-log");
const form = document.getElementById("chat-form");
const input = document.getElementById("chat-message-input");
const errorBox = document.getElementById("chat-error");

const protocol = window.location.protocol === "https:" ? "wss" : "ws";
const chatSocket = new WebSocket(`${protocol}://${window.location.host}/ws/chat/${otherUserId}/`);

const scrollToBottom = () => {
    chatLog.scrollTop = chatLog.scrollHeight;
};

const renderMessage = (payload) => {
    const emptyState = document.querySelector(".empty-chat");
    if (emptyState) {
        emptyState.remove();
    }

    const row = document.createElement("div");
    row.className = `message-row ${payload.sender_id === currentUserId ? "mine" : "theirs"}`;
    row.dataset.messageId = payload.message_id;
    row.innerHTML = `
        <div class="message-bubble">
            <div></div>
            <div class="message-meta">
                <span>${payload.timestamp}</span>
                ${payload.sender_id === currentUserId ? `<span class="read-status">${payload.is_read ? "✓✓" : "✓"}</span>` : ""}
            </div>
        </div>
    `;
    row.querySelector(".message-bubble > div").textContent = payload.message;
    chatLog.appendChild(row);
    scrollToBottom();
};

const updateReadStatuses = () => {
    document.querySelectorAll(".message-row.mine .read-status").forEach((item) => {
        item.textContent = "✓✓";
    });
};

chatSocket.onopen = () => {
    scrollToBottom();
};

chatSocket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === "error") {
        errorBox.textContent = data.error;
        return;
    }
    if (data.type === "messages_read" && data.reader_id === otherUserId) {
        updateReadStatuses();
        return;
    }
    if (data.type === "chat_message") {
        renderMessage(data);
        if (data.sender_id !== currentUserId) {
            updateReadStatuses();
        }
    }
};

chatSocket.onclose = () => {
    errorBox.textContent = "Chat connection closed. Refresh the page to reconnect.";
};

form.addEventListener("submit", (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) {
        errorBox.textContent = "Please type a message before sending.";
        return;
    }
    errorBox.textContent = "";
    chatSocket.send(JSON.stringify({ message }));
    input.value = "";
});

scrollToBottom();

