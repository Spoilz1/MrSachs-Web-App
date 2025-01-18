const messageHandler = {
    isResponding: false,
    init: function() {
        latexHandler.init(); // Initialize latexHandler
        this.sendButton = document.getElementById('send-button');
        this.messageInput = document.getElementById('message-input');
        this.chatContainer = document.getElementById('chat-container');
        this.clearButton = document.getElementById('clear-button');
        this.clearButton.addEventListener('click', this.clear.bind(this));
        this.sendButton.addEventListener('click', this.sendMessage.bind(this));
        this.messageInput.addEventListener('keydown', this.handleKeyPress.bind(this));
    },
    handleKeyPress: function(event) {
        if (event.key === 'Enter') {
            this.sendMessage();
        }
    },
    add: function(message, sender = 'auto') {
        if (message === 400) {
            return;
        }
        const messageDiv = document.createElement('div');
        if (sender === 'user') {
            messageDiv.className = 'User';
        } else if (sender === 'agent') {
            messageDiv.className = 'Agent';
        } else {
            const lastElement = this.chatContainer.lastElementChild;
            messageDiv.className = lastElement && lastElement.className === 'User' ? 'Agent' : 'User';
        }
        messageDiv.innerHTML = latexHandler.process(message);
        this.chatContainer.appendChild(messageDiv);
    },
    clear: function() { 
        this.chatContainer.innerHTML = '';
        try { 
            fetch('/clear', {
            method: 'POST'
            });
        } catch (error) {
            console.error('Error clearing chat:', error);
        }
    },
    sendMessage: async function() {
        if (this.isResponding) {
            return;
        } 
        const messageInputValue = this.messageInput.value;
        const formData = new FormData();
        if (messageInputValue) {
            this.add(messageInputValue, 'user');
            this.messageInput.value = '';
            formData.append('message', messageInputValue);
        }

        try {
            this.isResponding = true;
            this.sendButton.innerText = "Processing";
            const dots = document.createElement('span');
            dots.className = 'loading-dots';
            this.sendButton.appendChild(dots);
            // gray background 
            this.sendButton.classList.add('disabled');

            const response = await fetch('/chat', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();
            if (response.ok) {
                this.add(data.response, 'agent');
            } else {
                console.error('Error:', data.response);
            }
        } catch (error) {
            console.error('Error sending message:', error);
        } finally {
            this.isResponding = false;
            this.sendButton.innerText = "Send";
            this.sendButton.classList.remove('disabled');
        }
    },
    renderLatexDocument: function(latexCode) {
        const iframe = document.createElement('iframe');
        iframe.style.width = '100%';
        iframe.style.height = '500px';
        iframe.srcdoc = `
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <title>LaTeX Document</title>
                <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" integrity="sha384-nB0miv6/jRmo5UMMR1wu3Gz6NLsoTkbqJghGIsx//Rlm+ZU03BU6SQNC66uf4l5+" crossorigin="anonymous">
                <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" integrity="sha384-7zkQWkzuo3B5mTepMUcHkMB5jZaolc2xDwL6VFqjFALcbeS9Ggm/Yr2r3Dy4lfFg" crossorigin="anonymous"></script>
                <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.7.0/highlight.min.js"></script>
                <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.7.0/languages/latex.min.js"></script>
            </head>
            <body>
                <pre><code class="latex">${latexCode}</code></pre>
                <script>
                    document.addEventListener('DOMContentLoaded', (event) => {
                        document.querySelectorAll('code.latex').forEach((block) => {
                            hljs.highlightBlock(block);
                        });
                    });
                </script>
            </body>
            </html>
        `;
        this.chatContainer.appendChild(iframe);
    }
};
