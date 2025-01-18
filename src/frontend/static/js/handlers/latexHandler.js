const latexHandler = {
    init: function() {
        if (typeof katex === 'undefined') {
            console.error('KaTeX library is not loaded.');
        }
    },
    processLatex: function(text) {
        if (typeof katex === 'undefined') {
            console.error('KaTeX library is not loaded.');
            return text;
        }
        const latexPatterns = [
            { regex: /\$\$([\s\S]*?)\$\$|\\\[([\s\S]*?)\\\]/g, displayMode: true },
            { regex: /\$([^\$]+?)\$|\\\((.*?)\\\)/g, displayMode: false },
            { regex: /\\begin\{([\s\S]*?)\}([\s\S]*?)\\end\{([\s\S]*?)\}/g, displayMode: true }
        ];

        latexPatterns.forEach(({ regex, displayMode }) => {
            text = text.replace(regex, (match, formula1, formula2, formula3) => {
                const formula = formula1 || formula2 || formula3;
                try {
                    const rendered = katex.renderToString(formula.trim(), {
                        displayMode,
                        throwOnError: false,
                        strict: false,
                        macros: {
                            "\\R": "\\mathbb{R}",
                            "\\N": "\\mathbb{N}",
                            "\\Z": "\\mathbb{Z}"
                        }
                    });
                    return displayMode ? `<div class="latex-block">${rendered}</div>` : `<span class="latex-inline">${rendered}</span>`;
                } catch (error) {
                    console.error(`LaTeX ${displayMode ? 'Block' : 'Inline'} Error:`, error, formula);
                    return `<div class="latex-error">Failed to render: ${formula}</div>`;
                }
            });
        });

        return text;
    },
    processLatexDocument: function(latexCode) {
        return latexCode.replace(/\\begin\{document\}([\s\S]*?)\\end\{document\}/g, (match, content) => {
            return `<div class="latex-document">${content}</div>`;
        });
    },
    processMarkdown: function(text) {
        const markdownPatterns = [
            { regex: /^###\s*(.*)$/gm, replacement: '<h3>$1</h3>' },
            { regex: /^##\s*(.*)$/gm, replacement: '<h2>$1</h2>' },
            { regex: /^#\s*(.*)$/gm, replacement: '<h1>$1</h1>' },
            { regex: /\*\*(.*?)\*\*/g, replacement: '<strong>$1</strong>' },
            { regex: /^- (.*)$/gm, replacement: '<li>$1</li>' },
            { regex: /(<li>[\s\S]*?<\/li>)/g, replacement: '<ul>$1</ul>' },
            { regex: /^\d+\.\s(.*)$/gm, replacement: '<li>$1</li>' },
            { regex: /(<li>[\s\S]*?<\/li>)/g, replacement: (match) => /^\d+\./gm.test(match) ? `<ol>${match}</ol>` : match }
        ];

        markdownPatterns.forEach(({ regex, replacement }) => {
            text = text.replace(regex, replacement);
        });

        return text;
    },
    process: function(text) {
        text = this.processLatex(text);
        return this.processMarkdown(text);
    }
}