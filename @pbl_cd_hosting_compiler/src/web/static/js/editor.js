// CLIDE Web - JavaScript functionality

document.addEventListener("DOMContentLoaded", function() {
    console.log("DOM loaded, initializing editor");
    
    // Get references to DOM elements first
    const codeEditorElement = document.getElementById("code-editor");
    const runButton = document.getElementById("run-button");
    const clearOutputButton = document.getElementById("clear-output-button");
    const resetButton = document.getElementById("reset-button");
    const jitCheckbox = document.getElementById("jit-checkbox");
    const execTimeLabel = document.getElementById("exec-time");
    const outputConsole = document.getElementById("output-console");
    const lexerOutput = document.getElementById("lexer-output");
    const parserOutput = document.getElementById("parser-output");
    const semanticOutput = document.getElementById("semantic-output");
    const codegenOutput = document.getElementById("codegen-output");
    const toggleDocsButton = document.getElementById("toggle-docs");
    const docsContent = document.getElementById("docs-content");
    const docsPanel = document.getElementById("docs-panel");
    const toggleDocsIcon = document.getElementById("toggle-docs-icon");
    const mainContentSplit = document.getElementById("main-content-split");
    const leftPanel = document.querySelector(".left-panel");
    const rightPanel = document.querySelector(".right-panel");
    const verticalResizeHandle = document.getElementById("vertical-resize-handle");
    
    // Ensure we found all required elements
    if (!codeEditorElement) {
        console.error("Code editor element not found");
        return;
    }
    
    // Initialize CodeMirror editor
    const editor = CodeMirror.fromTextArea(codeEditorElement, {
        lineNumbers: true,
        indentUnit: 4,
        mode: "text/x-c++src", // Default to C-like syntax before we define custom mode
        theme: "default",
        lineWrapping: true,
        matchBrackets: true,
        viewportMargin: Infinity
    });
    
    console.log("CodeMirror editor initialized");
    
    // Try to define PBL custom mode if overlay is available
    if (CodeMirror.overlayMode) {
        try {
            // Define PBL syntax highlighting (extending C-like)
            CodeMirror.defineMode("pbl", function(config) {
                const cLike = CodeMirror.getMode(config, "text/x-c++src");
                return CodeMirror.overlayMode(cLike, {
                    token: function(stream, state) {
                        // PBL specific keywords
                        const keywords = ["BEGIN", "END", "IF", "ELSE", "LOOP", "RETURN", "NEXT", "MOVEOUT", "COMMENT"];
                        const word = stream.match(/^\b[A-Z_]+\b/);
                        
                        if (word && keywords.includes(word[0])) {
                            return "keyword";
                        }
                        
                        if (stream.match(/^COMMENT.*/)) {
                            return "comment";
                        }
                        
                        stream.next();
                        return null;
                    }
                });
            });
            editor.setOption("mode", "pbl");
            console.log("Custom PBL mode defined and applied");
        } catch (e) {
            console.error("Failed to define PBL mode:", e);
        }
    } else {
        console.warn("CodeMirror overlay mode not available, using C-like syntax");
    }
    
    // Implementation for resizable panels
    function setupResizablePanel(handle, panel, direction) {
        let startY, startHeight, startX, startWidth;
        
        handle.addEventListener('mousedown', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            if (direction === 'vertical') {
                // Vertical resize (left/right panels)
                startX = e.clientX;
                const leftRect = leftPanel.getBoundingClientRect();
                const rightRect = rightPanel.getBoundingClientRect();
                startWidth = {
                    left: leftRect.width,
                    right: rightRect.width,
                    total: leftRect.width + rightRect.width
                };
                
                document.addEventListener('mousemove', resizeVertical);
                document.addEventListener('mouseup', stopResize);
            } else {
                // Horizontal resize (up/down for individual panels)
                startY = e.clientY;
                startHeight = panel.offsetHeight;
                
                document.addEventListener('mousemove', resizeHorizontal);
                document.addEventListener('mouseup', stopResize);
            }
            
            // Add resize class to body for cursor
            document.body.classList.add(direction === 'vertical' ? 'resizing-ew' : 'resizing-ns');
        });
        
        function resizeHorizontal(e) {
            const newHeight = startHeight + (e.clientY - startY);
            if (newHeight > 100) { // Minimum height
                panel.style.height = newHeight + 'px';
                // Refresh CodeMirror if it's the editor panel
                if (panel.id === 'editor-panel') {
                    editor.refresh();
                }
            }
        }
        
        function resizeVertical(e) {
            const deltaX = e.clientX - startX;
            const newLeftWidth = startWidth.left + deltaX;
            const newRightWidth = startWidth.right - deltaX;
            
            // Set minimum width to 20% of total width
            const minWidth = startWidth.total * 0.2;
            
            if (newLeftWidth > minWidth && newRightWidth > minWidth) {
                // Calculate percentages
                const leftPercent = (newLeftWidth / startWidth.total) * 100;
                const rightPercent = 100 - leftPercent;
                
                // Apply new widths
                leftPanel.style.width = leftPercent + '%';
                rightPanel.style.width = rightPercent + '%';
                
                // Refresh editor to adjust its size
                editor.refresh();
            }
        }
        
        function stopResize() {
            document.removeEventListener('mousemove', resizeHorizontal);
            document.removeEventListener('mousemove', resizeVertical);
            document.removeEventListener('mouseup', stopResize);
            document.body.classList.remove('resizing-ew', 'resizing-ns');
        }
    }
    
    // Setup resizable panels
    if (verticalResizeHandle) {
        setupResizablePanel(verticalResizeHandle, null, 'vertical');
    }
    
    const resizeHandles = document.querySelectorAll('.resize-handle');
    resizeHandles.forEach(handle => {
        const panel = handle.parentElement;
        setupResizablePanel(handle, panel, 'horizontal');
    });
    
    // Load documentation immediately
    loadDocumentation();
    
    // Explicitly define runCode function before attaching event listeners
    function runCode() {
        console.log("Run button clicked");
        
        // Clear previous output
        clearOutput();
        
        // Show loading indicator in output console
        outputConsole.textContent = "Running code...";
        
        // Get code from editor
        const sourceCode = editor.getValue();
        
        // Check if JIT is enabled
        const useJit = jitCheckbox.checked;
        
        console.log("Sending code to server for execution", { useJit });
        
        // Send code to server for execution
        fetch('/run', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                code: sourceCode,
                use_jit: useJit
            })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log("Response received from server", data);
            
            // Update output console
            outputConsole.textContent = data.output || "No output";
            
            // Update compiler pipeline tabs
            lexerOutput.textContent = data.lexer_output || "";
            
            // Update parser output based on data.parser_output
            if (data.parser_output) {
                const formattedAST = formatASTOutput(data.parser_output);
                parserOutput.innerHTML = formattedAST; // Use innerHTML to render HTML tags
            } else {
                parserOutput.textContent = "";
            }
            
            // Semantic tab has a default message
            
            // Update codegen output based on JIT mode
            if (useJit) {
                // For JIT mode, extract LLVM IR from the output if available
                const llvmIR = extractLLVMIR(data.output);
                codegenOutput.textContent = llvmIR || data.codegen_output || "LLVM IR code not available";
            } else {
                codegenOutput.textContent = data.codegen_output || "";
            }
            
            // Update execution time
            execTimeLabel.textContent = `Execution Time: ${data.execution_time}s`;
            
            // Highlight error if there is one
            if (data.error) {
                outputConsole.classList.add("text-danger");
            } else {
                outputConsole.classList.remove("text-danger");
            }
        })
        .catch(error => {
            console.error("Error running code:", error);
            outputConsole.textContent = `Error: ${error.message}`;
            outputConsole.classList.add("text-danger");
        });
    }
    
    // Format AST output to make it more readable
    function formatASTOutput(astText) {
        try {
            // Replace object IDs with more readable format
            astText = astText.replace(/<pbl_parser\.\w+ object at 0x[0-9a-f]+>/g, match => {
                const typeName = match.match(/pbl_parser\.(\w+)/)[1];
                return `<${typeName}>`;
            });
            
            // Add proper indentation for hierarchical structure
            const lines = astText.split('\n');
            let result = '';
            let indentLevel = 0;
            
            for (const line of lines) {
                // Determine indent changes
                if (line.includes('}') && !line.includes('{')) {
                    indentLevel = Math.max(0, indentLevel - 1); // Ensure no negative indentation
                }
                
                // Add the line with proper indentation
                if (line.trim()) {
                    result += '  '.repeat(indentLevel) + line + '\n';
                } else {
                    result += '\n'; // Preserve empty lines
                }
                
                // Check if we need to increase indent for next line
                if (line.includes('{') && !line.includes('}')) {
                    indentLevel++;
                }
                
                // Special case for statements lists
                if (line.includes("'statements'")) {
                    indentLevel++;
                }
            }
            
            // Make important nodes stand out
            result = result.replace(/Program:/g, '<strong>Program:</strong>');
            result = result.replace(/VariableDeclaration:/g, '<strong>VariableDeclaration:</strong>');
            result = result.replace(/ReturnStatement:/g, '<strong>ReturnStatement:</strong>');
            result = result.replace(/PrintStatement:/g, '<strong>PrintStatement:</strong>');
            result = result.replace(/FunctionDeclaration:/g, '<strong>FunctionDeclaration:</strong>');
            
            return result;
        } catch (e) {
            console.error('Error formatting AST:', e);
            return astText; // Return original if formatting fails
        }
    }
    
    // Extract LLVM IR from output text
    function extractLLVMIR(outputText) {
        if (!outputText) return null;
        
        const irMatch = outputText.match(/Generated LLVM IR:.*?={10,}\s*([\s\S]*?)={10,}/);
        if (irMatch && irMatch[1]) {
            return irMatch[1].trim();
        }
        
        return null;
    }
    
    // Function to clear output
    function clearOutput() {
        console.log("Clear output button clicked");
        outputConsole.textContent = "";
        outputConsole.classList.remove("text-danger");
        execTimeLabel.textContent = "Execution Time: 0.00s";
        lexerOutput.textContent = "";
        parserOutput.textContent = "";
        semanticOutput.textContent = "Semantic analysis not implemented in this version.\nThis tab would show variable scopes, type information, and semantic errors.";
        codegenOutput.textContent = "";
    }
    
    // Function to reset code
    function resetCode() {
        console.log("Reset code button clicked");
        
        // Get default code from hidden input if available, otherwise use hardcoded default
        const defaultCodeInput = document.getElementById("default-code");
        if (defaultCodeInput && defaultCodeInput.value) {
            editor.setValue(defaultCodeInput.value);
        } else {
            editor.setValue(
`COMMENT Welcome to PBL Language with JIT compiler

println "Hello, World!"

COMMENT Simple arithmetic
var x = 10
var y = 20
var result = x + y
println "x + y =", result

COMMENT Create and initialize an array
var arr[5]
LOOP var i = 0, 4, 1
BEGIN
    arr[i] = i * 2
    println "arr[", i, "] =", arr[i]
END

COMMENT Return the sum
RETURN result`);
        }
        
        clearOutput();
    }
    
    // Function to toggle documentation panel
    function toggleDocs() {
        console.log("Toggle docs button clicked");
        const isVisible = docsContent.style.display !== "none";
        
        if (isVisible) {
            docsContent.style.display = "none";
            toggleDocsIcon.textContent = "+";
            docsPanel.style.height = "32px"; // Collapse to just show the header
        } else {
            docsContent.style.display = "block";
            toggleDocsIcon.textContent = "−";
            docsPanel.style.height = ""; // Reset height to default
        }
        
        // Refresh CodeMirror to adjust layout
        editor.refresh();
    }
    
    // Load documentation from server
    function loadDocumentation() {
        console.log("Loading documentation");
        
        // Show loading indicator
        docsContent.innerHTML = `
            <div class="d-flex align-items-center">
                <div class="spinner-border text-primary me-2" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <span>Loading documentation...</span>
            </div>
        `;
        
        fetch('/docs')
            .then(response => {
                if (!response.ok) {
                    throw new Error(`Server error: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                console.log("Documentation loaded");
                if (data.docs) {
                    docsContent.innerHTML = data.docs;
                } else {
                    throw new Error("Documentation data is empty");
                }
            })
            .catch(error => {
                console.error("Error loading docs:", error);
                docsContent.innerHTML = "<p class='text-danger'>Error loading documentation. Please try refreshing the page.</p>";
            });
    }
    
    // Add event listeners after functions are defined
    console.log("Adding event listeners to buttons");
    
    runButton.addEventListener("click", function(event) {
        event.preventDefault();
        runCode();
    });
    
    clearOutputButton.addEventListener("click", function(event) {
        event.preventDefault();
        clearOutput();
    });
    
    resetButton.addEventListener("click", function(event) {
        event.preventDefault();
        resetCode();
    });
    
    toggleDocsButton.addEventListener("click", function(event) {
        event.preventDefault();
        toggleDocs();
    });
    
    // Add keyboard shortcuts
    editor.setOption("extraKeys", {
        "Ctrl-Enter": runCode,
        "Tab": function(cm) { cm.execCommand("indentMore"); },
        "Shift-Tab": function(cm) { cm.execCommand("indentLess"); }
    });
    
    // Set initial state
    docsContent.style.display = "block";
    
    // Set up responsiveness for the editor on window resize
    window.addEventListener('resize', function() {
        editor.refresh();
    });
    
    console.log("CLIDE Web initialized");
}); 