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
        this.messageInput.addEventListener('input', this.autoResize.bind(this));
        // Set initial height
        this.autoResize({ target: this.messageInput });
    },
    handleKeyPress: function(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            this.sendMessage();
        }
    },
    add: async function(message, sender = 'auto') {
        if (message === 400 ) {
            return;
        }
        // Test the connection before sending the message
        try {
            const testResponse = await fetch('/test_connection', {
                method: 'POST'
            });

            // If the connection test fails, inform the user
            if (!testResponse.ok) {
                return;
            }
        } catch (error) {
            console.error('Connection test failed:', error);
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
        
        // Process code blocks first, then LaTeX
        message = codeblockHandler.process(message);
        messageDiv.innerHTML = latexHandler.process(message);
        this.chatContainer.appendChild(messageDiv);
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
        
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
        if (this.isResponding || (!this.messageInput.value.trim() && !audioHandler.hasAudio)) {
            return;
        } 
        const messageInputValue = this.messageInput.value;
        const formData = new FormData();
        if (messageInputValue) {
            this.add(messageInputValue, 'user');
            this.messageInput.value = '';
            this.autoResize({ target: this.messageInput }); // Add this line
            this.messageInput.blur(); // Add this line to blur the input field
            formData.append('message', messageInputValue);
        }

        try {
            this.isResponding = true;
            this.sendButton.innerText = "";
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
                audioHandler.hasAudio = false;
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
    autoResize: function(event) {
        const textarea = event.target;
        const inputArea = document.getElementById('input-area');

        // Reset height to auto to calculate the scrollHeight
        textarea.style.height = 'auto';
        const maxHeight = parseInt(getComputedStyle(textarea).getPropertyValue('max-height')) || 150;
        const newHeight = Math.min(textarea.scrollHeight, maxHeight);

        textarea.style.height = newHeight + 'px';

        // Toggle scrollbar based on max height
        if (textarea.scrollHeight > maxHeight) { // Match the maxHeight
            textarea.classList.add('scrollable');
            // Optionally, adjust input-area styles if needed
        } else {
            textarea.classList.remove('scrollable');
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
