document.addEventListener('DOMContentLoaded', () => {
    const chatContainer = document.getElementById('chat-container');
    const inputField = document.getElementById('user-input');
    const sendButton = document.getElementById('send-btn');
    const statusText = document.getElementById('status-text');

    // Helper to scroll to bottom
    const scrollToBottom = () => {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    };

    // Helper to add a message to the UI
    const addMessage = (text, sender) => {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', sender);
        messageDiv.textContent = text;
        chatContainer.appendChild(messageDiv);
        scrollToBottom();
    };

    // Helper to handle sending a message
    const sendMessage = async () => {
        const messageText = inputField.value.trim();
        if (!messageText) return;

        // User message
        addMessage(messageText, 'user');
        inputField.value = '';
        inputField.disabled = true;
        sendButton.disabled = true;
        statusText.textContent = "L'IA réfléchit...";

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: messageText })
            });

            if (!response.ok) {
                throw new Error('Network response was not ok');
            }

            const data = await response.json();
            
            // Bot response
            // Simulate typing delay for more realism (optional but nice)
            setTimeout(() => {
                addMessage(data.response, 'bot');
                statusText.textContent = "En ligne";
                inputField.disabled = false;
                sendButton.disabled = false;
                inputField.focus();
                
                // Update stage indicator if needed
                if (data.stage === 'finished') {
                    statusText.textContent = "Entretien terminé";
                    inputField.disabled = true;
                    sendButton.disabled = true;
                }
            }, 500);

        } catch (error) {
            console.error('Error:', error);
            addMessage("Désolé, une erreur est survenue. Veuillez réessayer.", 'bot');
            inputField.disabled = false;
            sendButton.disabled = false;
            statusText.textContent = "Erreur de connexion";
        }
    };

    // Event listeners
    sendButton.addEventListener('click', sendMessage);

    inputField.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Focus input on load
    inputField.focus();
});
