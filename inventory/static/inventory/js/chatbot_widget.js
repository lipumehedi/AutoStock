// Floating AI chatbot widget: toggle panel + send questions to the chatbot view.
document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('cwBtn');
    const panel = document.getElementById('cwPanel');
    const closeBtn = document.getElementById('cwClose');
    const input = document.getElementById('cwInput');
    const sendBtn = document.getElementById('cwSend');
    const messages = document.getElementById('cwMessages');
    if (!btn || !panel) return;

    btn.addEventListener('click', function () {
        panel.classList.toggle('open');
        if (panel.classList.contains('open')) input.focus();
    });
    closeBtn.addEventListener('click', function () {
        panel.classList.remove('open');
    });

    function addMessage(text, who) {
        const div = document.createElement('div');
        div.className = 'cw-msg ' + (who === 'user' ? 'cw-user' : 'cw-bot');
        div.textContent = text;
        messages.appendChild(div);
        messages.scrollTop = messages.scrollHeight;
        return div;
    }

    async function send() {
        const text = input.value.trim();
        if (!text) return;
        addMessage(text, 'user');
        input.value = '';
        const typing = addMessage('...', 'bot');
        const csrf = document.querySelector('input[name=csrfmiddlewaretoken]').value;
        try {
            const res = await fetch(window.CW_ASK_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
                body: JSON.stringify({ message: text }),
            });
            const data = await res.json();
            typing.textContent = data.reply;
        } catch (e) {
            typing.textContent = 'Sorry, connection problem. Please try again.';
        }
        messages.scrollTop = messages.scrollHeight;
    }

    sendBtn.addEventListener('click', send);
    input.addEventListener('keydown', function (event) {
        if (event.key === 'Enter') send();
    });
});
