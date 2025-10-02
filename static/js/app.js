// Research Assistant AI - Frontend Application

class ResearchAssistantApp {
    constructor() {
        this.sessionId = this.generateSessionId();
        this.documents = [];
        this.queryCount = 0;
        this.initializeElements();
        this.attachEventListeners();
        this.initializeSession();
        this.autoResizeTextarea();
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    initializeElements() {
        // Upload elements
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.browseBtn = document.getElementById('browseBtn');
        this.uploadProgress = document.getElementById('uploadProgress');
        this.progressFill = document.getElementById('progressFill');
        this.progressText = document.getElementById('progressText');

        // Chat elements
        this.chatMessages = document.getElementById('chatMessages');
        this.chatInput = document.getElementById('chatInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.alertContainer = document.getElementById('alertContainer');

        // Document list
        this.documentList = document.getElementById('documentList');

        // Stats
        this.docCount = document.getElementById('docCount');
        this.queryCountEl = document.getElementById('queryCount');
        this.memoryCount = document.getElementById('memoryCount');
        this.sessionIdEl = document.getElementById('sessionId');
        this.shortTermCount = document.getElementById('shortTermCount');
        this.longTermCount = document.getElementById('longTermCount');

        // Set welcome time
        document.getElementById('welcomeTime').textContent = this.getCurrentTime();
    }

    attachEventListeners() {
        // Upload listeners
        this.browseBtn.addEventListener('click', () => this.fileInput.click());
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));

        // Drag and drop
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', (e) => this.handleDragLeave(e));
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));
        this.uploadArea.addEventListener('click', () => this.fileInput.click());

        // Chat listeners
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.chatInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        this.chatInput.addEventListener('input', () => {
            this.sendBtn.disabled = !this.chatInput.value.trim();
        });
    }

    autoResizeTextarea() {
        this.chatInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        });
    }

    handleDragOver(e) {
        e.preventDefault();
        this.uploadArea.classList.add('dragging');
    }

    handleDragLeave(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragging');
    }

    handleDrop(e) {
        e.preventDefault();
        this.uploadArea.classList.remove('dragging');
        const files = Array.from(e.dataTransfer.files).filter(f => f.type === 'application/pdf');
        if (files.length > 0) {
            this.uploadFiles(files);
        } else {
            this.showAlert('Please upload only PDF files', 'error');
        }
    }

    handleFileSelect(e) {
        const files = Array.from(e.target.files);
        if (files.length > 0) {
            this.uploadFiles(files);
        }
        e.target.value = ''; // Reset input
    }

    async uploadFiles(files) {
        for (const file of files) {
            await this.uploadSingleFile(file);
        }
    }

    async uploadSingleFile(file) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('session_id', this.sessionId);

        this.showUploadProgress(0);

        try {
            // Show initial progress
            this.progressText.textContent = 'Uploading PDF...';

            // Simulate progress for better UX
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += Math.random() * 15;
                if (progress > 90) progress = 90;
                this.showUploadProgress(Math.floor(progress));
            }, 500);

            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            clearInterval(progressInterval);

            const result = await response.json();

            if (result.success) {
                this.showUploadProgress(100);
                setTimeout(() => this.hideUploadProgress(), 1000);

                this.showAlert(`Successfully uploaded: ${file.name}`, 'success');
                this.documents.push(result.document);
                this.updateDocumentList();
                this.updateStats();

                // Enable chat if this is first document
                if (this.documents.length === 1) {
                    this.sendBtn.disabled = false;
                }
            } else {
                this.hideUploadProgress();
                this.showAlert(`Upload failed: ${result.error}`, 'error');
            }
        } catch (error) {
            this.hideUploadProgress();
            this.showAlert(`Upload error: ${error.message}`, 'error');
        }
    }

    showUploadProgress(percent) {
        this.uploadProgress.classList.add('active');
        this.progressFill.style.width = percent + '%';
        this.progressText.textContent = `Uploading... ${percent}%`;
    }

    hideUploadProgress() {
        this.uploadProgress.classList.remove('active');
        this.progressFill.style.width = '0%';
    }

    updateDocumentList() {
        if (this.documents.length === 0) {
            this.documentList.innerHTML = `
                <div class="empty-state">
                    <p>No documents uploaded yet</p>
                    <p style="font-size: 12px; margin-top: 8px;">Upload a PDF to get started</p>
                </div>
            `;
            return;
        }

        this.documentList.innerHTML = this.documents.map((doc, index) => `
            <div class="document-item" data-doc-id="${doc.document_id}">
                <div class="document-info">
                    <div class="document-name">📄 ${doc.name}</div>
                    <div class="document-meta">${doc.chunks_count} chunks</div>
                </div>
                <div class="document-actions">
                    <button class="btn-icon btn-view" onclick="app.viewDocument('${doc.document_id}')" title="View summary">
                        👁️
                    </button>
                    <button class="btn-icon btn-delete" onclick="app.deleteDocument('${doc.document_id}')" title="Delete">
                        🗑️
                    </button>
                </div>
            </div>
        `).join('');
    }

    async viewDocument(docId) {
        this.addMessage('user', `Generate a summary of document: ${docId}`);

        try {
            const response = await fetch('/api/summary', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    document_id: docId
                })
            });

            const result = await response.json();

            if (result.success) {
                this.addMessage('ai', result.summary, null, true);
            } else {
                this.showAlert('Failed to generate summary', 'error');
            }
        } catch (error) {
            this.showAlert(`Error: ${error.message}`, 'error');
        }
    }

    deleteDocument(docId) {
        if (confirm('Are you sure you want to delete this document?')) {
            this.documents = this.documents.filter(doc => doc.document_id !== docId);
            this.updateDocumentList();
            this.updateStats();
            this.showAlert('Document deleted', 'success');
        }
    }

    async sendMessage() {
        const question = this.chatInput.value.trim();
        if (!question) return;

        // Clear input
        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';
        this.sendBtn.disabled = true;

        // Add user message
        this.addMessage('user', question);

        // Show typing indicator
        const typingIndicator = this.showTypingIndicator();

        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    question: question
                })
            });

            const result = await response.json();

            // Remove typing indicator
            typingIndicator.remove();

            if (result.success) {
                this.addMessage('ai', result.answer, result.sources);
                this.queryCount++;
                this.updateStats();
            } else {
                this.addMessage('ai', `Error: ${result.error}`);
            }
        } catch (error) {
            typingIndicator.remove();
            this.addMessage('ai', `Error: ${error.message}`);
        }

        this.sendBtn.disabled = false;
    }

    addMessage(type, text, sources = null, isSummary = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;

        const avatar = type === 'user' ? '👤' : '🤖';
        const name = type === 'user' ? 'You' : 'Research Assistant';

        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            sourcesHtml = `
                <div class="source-citations">
                    <strong>📚 Sources:</strong>
                    ${sources.map(s => `
                        <div class="source-item">
                            <span class="source-name">${s.document_name}</span> - Chunk ${s.chunk_index}
                        </div>
                    `).join('')}
                </div>
            `;
        }

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-header">${name}</div>
                <div class="message-text">
                    ${this.formatMessage(text)}
                    ${sourcesHtml}
                </div>
                <div class="message-time">${this.getCurrentTime()}</div>
            </div>
        `;

        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    formatMessage(text) {
        // Basic markdown-like formatting
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\n/g, '<br>')
            .replace(/- (.*?)(<br>|$)/g, '<li>$1</li>')
            .replace(/(<li>.*<\/li>)/s, '<ul style="margin: 8px 0; padding-left: 20px;">$1</ul>');
    }

    showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message ai-message';
        typingDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="typing-indicator active">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        this.chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
        return typingDiv;
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    showAlert(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;

        const icon = type === 'success' ? '✅' : type === 'error' ? '❌' : 'ℹ️';
        alertDiv.innerHTML = `<span>${icon}</span><span>${message}</span>`;

        this.alertContainer.appendChild(alertDiv);

        setTimeout(() => {
            alertDiv.style.transition = 'opacity 0.3s ease';
            alertDiv.style.opacity = '0';
            setTimeout(() => alertDiv.remove(), 300);
        }, 4000);
    }

    async updateStats() {
        try {
            const response = await fetch('/api/stats', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: this.sessionId })
            });

            const stats = await response.json();

            if (stats.success) {
                this.docCount.textContent = stats.data.documents_stored;
                this.queryCountEl.textContent = this.queryCount;
                this.memoryCount.textContent = stats.data.long_term_items;
                this.shortTermCount.textContent = `${stats.data.short_term_messages} / 20`;
                this.longTermCount.textContent = stats.data.long_term_items;
            }
        } catch (error) {
            console.error('Failed to update stats:', error);
        }
    }

    async initializeSession() {
        this.sessionIdEl.textContent = this.sessionId.substring(0, 16) + '...';
        await this.updateStats();
    }

    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }
}

// Initialize app when DOM is ready
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new ResearchAssistantApp();
});
