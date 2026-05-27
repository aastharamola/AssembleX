document.addEventListener('DOMContentLoaded', () => {
    const compileBtn     = document.getElementById('compileBtn');
    const clearBtn       = document.getElementById('clearBtn');
    const downloadBtn    = document.getElementById('downloadBtn');
    const assemblyOutput = document.getElementById('assemblyOutput');
    const tokensOutput   = document.getElementById('tokensOutput');
    const symbolsOutput  = document.getElementById('symbolsOutput');
    const errorsOutput   = document.getElementById('errorsOutput');
    const tokenCount     = document.getElementById('tokenCount');
    const lineIndicator  = document.getElementById('lineIndicator');
    const editor         = document.getElementById('codeEditor');

    let lastAssembly = [];

    compileBtn.addEventListener('click', () => doCompile());

    async function doCompile() {
        assemblyOutput.textContent = 'Compiling...';
        tokensOutput.innerHTML     = '';
        symbolsOutput.innerHTML    = '';
        errorsOutput.innerHTML     = '';
        tokenCount.textContent     = '';
        clearErrorHighlight();

        try {
            compileBtn.disabled     = true;
            compileBtn.textContent  = 'Processing...';
            downloadBtn.disabled    = true;

            const response = await fetch('/compile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: editor.value })
            });

            const data = await response.json();

            if (data.errors && data.errors.length > 0) {
                errorsOutput.innerHTML = data.errors.map(e =>
                    `<div class="error-item">⚠ ${escapeHTML(e)}</div>`
                ).join('');
                assemblyOutput.textContent = '— Compilation failed —';
                highlightErrorLine(data.errors[0]);
            } else {
                lastAssembly = data.assembly || [];
                if (lastAssembly.length > 0) {
                    assemblyOutput.innerHTML = lastAssembly.map(line =>
                        `<span class="${classifyAsm(line)}">${escapeHTML(line)}</span>`
                    ).join('\n');
                    downloadBtn.disabled = false;
                } else {
                    assemblyOutput.textContent = 'No assembly generated.';
                }
            }

            if (data.tokens && data.tokens.length > 0) {
                tokenCount.textContent = `${data.tokens.length} tokens`;
                tokensOutput.innerHTML = data.tokens.map(t =>
                    `<div class="token-item">
                        <span class="token-type">${escapeHTML(t.type)}</span>
                        <span class="token-value">${escapeHTML(String(t.value))}</span>
                        <span class="token-line">L${t.line}</span>
                    </div>`
                ).join('');
            }

            if (data.symbols && Object.keys(data.symbols).length > 0) {
                symbolsOutput.innerHTML =
                    '<div class="sym-heading">Variables in Memory:</div>' +
                    Object.entries(data.symbols).map(([id, addr]) =>
                        `<div class="symbol-item">
                            <span>${escapeHTML(id)}</span>
                            <span>${escapeHTML(addr)}</span>
                        </div>`
                    ).join('');
            } else {
                symbolsOutput.innerHTML = '<em>No variables declared.</em>';
            }

        } catch (err) {
            errorsOutput.textContent = 'Network or server error occurred.';
            console.error(err);
        } finally {
            compileBtn.disabled    = false;
            compileBtn.textContent = 'Compile to 8085';
        }
    }

    clearBtn.addEventListener('click', () => {
        editor.value               = '';
        assemblyOutput.textContent = '';
        tokensOutput.innerHTML     = '';
        symbolsOutput.innerHTML    = '';
        errorsOutput.innerHTML     = '';
        tokenCount.textContent     = '';
        lineIndicator.textContent  = '';
        lastAssembly               = [];
        downloadBtn.disabled       = true;
        clearErrorHighlight();
        editor.focus();
    });

    downloadBtn.addEventListener('click', () => {
        if (lastAssembly.length === 0) return;
        const blob = new Blob([lastAssembly.join('\n')], { type: 'text/plain' });
        const url  = URL.createObjectURL(blob);
        const a    = document.createElement('a');
        a.href = url; a.download = 'output.asm'; a.click();
        URL.revokeObjectURL(url);
    });

    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') { e.preventDefault(); doCompile(); }
        if (e.ctrlKey && e.key === 'l')     { e.preventDefault(); clearBtn.click(); }
    });

    editor.addEventListener('keydown', (e) => {
        if (e.key === 'Tab') {
            e.preventDefault();
            const s = editor.selectionStart;
            editor.value = editor.value.substring(0, s) + '    ' + editor.value.substring(editor.selectionEnd);
            editor.selectionStart = editor.selectionEnd = s + 4;
        }
    });

    editor.addEventListener('keyup',  updateLineIndicator);
    editor.addEventListener('click',  updateLineIndicator);

    function updateLineIndicator() {
        const text = editor.value.substring(0, editor.selectionStart);
        const line = text.split('\n').length;
        const col  = text.split('\n').pop().length + 1;
        lineIndicator.textContent = `Ln ${line}, Col ${col}`;
    }

    function highlightErrorLine(errorMsg) {
        const match = errorMsg.match(/line (\d+)/i);
        if (!match) return;
        const targetLine = parseInt(match[1]);
        const lines      = editor.value.split('\n');
        let charPos      = 0;
        for (let i = 0; i < targetLine - 1 && i < lines.length; i++) {
            charPos += lines[i].length + 1;
        }
        editor.focus();
        editor.setSelectionRange(charPos, charPos + (lines[targetLine - 1] || '').length);
        editor.classList.add('editor-error');
    }

    function clearErrorHighlight() {
        editor.classList.remove('editor-error');
    }

    editor.addEventListener('input', clearErrorHighlight);

    function classifyAsm(line) {
        const t = line.trim();
        if (t.startsWith(';') || t.startsWith('Variable')) return 'asm-comment';
        if (/^(JMP|JZ|JNZ|JM|JP|JC|JNC)\b/.test(t))       return 'asm-jump';
        if (/^(CALL|RET|HLT)\b/.test(t))                   return 'asm-control';
        if (/^(MVI|MOV|LDA|STA|LHLD|SHLD)\b/.test(t))     return 'asm-data';
        if (/^(ADD|SUB|INR|DCR|CMP|PUSH|POP)\b/.test(t))   return 'asm-arith';
        if (/^(IN|OUT)\b/.test(t))                          return 'asm-io';
        if (/:\s*(;.*)?$/.test(t))                          return 'asm-label';
        return 'asm-default';
    }

    function escapeHTML(str) {
        return String(str).replace(/[&<>'"]/g, tag => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;'
        }[tag] || tag));
    }
});