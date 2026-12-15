const messagesBox = document.getElementById('chat-messages');
const input = document.getElementById('chat-input');
const sendBtn = document.getElementById('chat-send');

function addMessage(text, who) {
    const div = document.createElement('div');
    div.className = 'msg ' + who;
    div.textContent = text;
    messagesBox.appendChild(div);
    messagesBox.scrollTop = messagesBox.scrollHeight;
    return div;
}

async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;
    addMessage(text, 'user');
    input.value = '';
    const waiting = addMessage('Thinking...', 'bot');
    try {
        const res = await fetch(window.ASK_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': window.CSRF_TOKEN
            },
            body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        waiting.textContent = data.reply;
    } catch (e) {
        waiting.textContent = 'Network error. Please try again.';
    }
    messagesBox.scrollTop = messagesBox.scrollHeight;
}

sendBtn.addEventListener('click', sendMessage);
input.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') sendMessage();
});
