const codeblockHandler = { 
    init: function() {
        hljs.highlightAll();
    },

    process: function(text) {
        if (!text) return text;

        // Replace ```language\ncode\n``` blocks
        text = text.replace(/```(\w+)?\n([\s\S]*?)\n```/g, (match, language, code) => {
            language = language || 'plaintext';
            const highlightedCode = hljs.highlight(code.trim(), {
                language: language,
                ignoreIllegals: true
            }).value;
            
            return `<pre data-language="${language}"><code class="hljs language-${language}">${highlightedCode}</code></pre>`;
        });

        // Replace inline `code` blocks
        text = text.replace(/`([^`]+)`/g, '<code class="inline-code">$1</code>');

        return text;
    }
};