// API Base URL
const API_BASE = '/api';

// Global state
let chatbots = [];
let currentChatbotId = null;
let selectedFiles = [];
let currentFilter = 'all';

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadChatbots();
    setupDragAndDrop();
    // Auto-refresh every 30 seconds
    setInterval(loadChatbots, 30000);
});

// Load all chatbots
async function loadChatbots() {
    try {
        const response = await fetch(`${API_BASE}/chatbots/`);
        if (!response.ok) throw new Error('Failed to load chatbots');

        chatbots = await response.json();
        updateDashboardStats();
        renderChatbots();
    } catch (error) {
        console.error('Error loading chatbots:', error);
        showToast('Failed to load chatbots', 'error');
    }
}

// Update dashboard statistics
async function updateDashboardStats() {
    const totalBots = chatbots.length;
    const activeBots = chatbots.filter(bot => bot.is_active).length;

    // Update header stats
    document.getElementById('totalBotsHeader').textContent = totalBots;
    document.getElementById('activeBotsHeader').textContent = activeBots;

    // Update main stats
    document.getElementById('totalBots').textContent = totalBots;
    document.getElementById('activeBots').textContent = activeBots;

    // Calculate total documents and chunks
    let totalDocs = 0;
    let totalChunks = 0;

    for (const bot of chatbots) {
        try {
            const statsResponse = await fetch(`${API_BASE}/chatbots/${bot.id}/stats`);
            if (statsResponse.ok) {
                const stats = await statsResponse.json();
                totalDocs += stats.total_documents || 0;
                totalChunks += stats.total_chunks || 0;
            }
        } catch (error) {
            console.error(`Error loading stats for bot ${bot.id}:`, error);
        }
    }

    document.getElementById('totalDocuments').textContent = totalDocs;
    document.getElementById('totalChunks').textContent = totalChunks;
}

// Render chatbots
function renderChatbots() {
    const container = document.getElementById('chatbotsContainer');
    const emptyState = document.getElementById('emptyState');

    // Filter chatbots
    let filteredBots = chatbots;
    if (currentFilter === 'active') {
        filteredBots = chatbots.filter(bot => bot.is_active);
    } else if (currentFilter === 'inactive') {
        filteredBots = chatbots.filter(bot => !bot.is_active);
    }

    if (filteredBots.length === 0) {
        container.innerHTML = '';
        emptyState.style.display = 'block';
        return;
    }

    emptyState.style.display = 'none';
    container.innerHTML = filteredBots.map(bot => createChatbotCard(bot)).join('');

    // Load stats for each bot
    filteredBots.forEach(bot => loadBotStats(bot.id));
}

// Create chatbot card HTML
function createChatbotCard(bot) {
    const createdDate = new Date(bot.created_at).toLocaleDateString();
    return `
        <div class="chatbot-card" onclick="viewChatbotDetails(${bot.id})">
            <div class="chatbot-card-header">
                <div class="chatbot-info">
                    <h3>${bot.name}</h3>
                    <p>${bot.description || 'No description'}</p>
                    <p style="font-size: 0.75rem; color: #a0aec0; margin-top: 0.5rem;">
                        Created: ${createdDate}
                    </p>
                </div>
                <span class="chatbot-status ${bot.is_active ? 'status-active' : 'status-inactive'}">
                    ${bot.is_active ? 'Active' : 'Inactive'}
                </span>
            </div>
            
            <div class="chatbot-stats">
                <div class="chatbot-stat">
                    <div class="chatbot-stat-value" id="docs-${bot.id}">-</div>
                    <div class="chatbot-stat-label">Documents</div>
                </div>
                <div class="chatbot-stat">
                    <div class="chatbot-stat-value" id="chunks-${bot.id}">-</div>
                    <div class="chatbot-stat-label">Chunks</div>
                </div>
                <div class="chatbot-stat">
                    <div class="chatbot-stat-value" id="vectors-${bot.id}">-</div>
                    <div class="chatbot-stat-label">Vectors</div>
                </div>
            </div>
            
            <div class="chatbot-actions" onclick="event.stopPropagation()">
                <button class="btn-icon" onclick="openUploadModal(${bot.id})">
                    📤 Upload
                </button>
                <button class="btn-icon" onclick="toggleBotStatus(${bot.id}, ${!bot.is_active})">
                    ${bot.is_active ? '⏸️ Pause' : '▶️ Activate'}
                </button>
                <button class="btn-icon" onclick="deleteChatbot(${bot.id}, '${bot.name}')">
                    🗑️ Delete
                </button>
            </div>
        </div>
    `;
}

// Load bot statistics
async function loadBotStats(botId) {
    try {
        const response = await fetch(`${API_BASE}/chatbots/${botId}/stats`);
        if (!response.ok) return;

        const stats = await response.json();
        document.getElementById(`docs-${botId}`).textContent = stats.total_documents || 0;
        document.getElementById(`chunks-${botId}`).textContent = stats.total_chunks || 0;
        document.getElementById(`vectors-${botId}`).textContent = stats.vector_store_size || 0;
    } catch (error) {
        console.error(`Error loading stats for bot ${botId}:`, error);
    }
}

// Switch tab
function switchTab(filter) {
    currentFilter = filter;

    // Update tab styles
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    event.target.classList.add('active');

    renderChatbots();
}

// Open create modal
function openCreateModal() {
    document.getElementById('createModal').classList.add('active');
    document.getElementById('botName').value = '';
    document.getElementById('botDescription').value = '';
    document.getElementById('creationProgress').style.display = 'none';
}

// Close create modal
function closeCreateModal() {
    document.getElementById('createModal').classList.remove('active');
}

// Create chatbot
async function createChatbot(event) {
    event.preventDefault();

    const name = document.getElementById('botName').value.trim();
    const description = document.getElementById('botDescription').value.trim();

    if (!name) {
        showToast('Please enter a chatbot name', 'error');
        return;
    }

    const createBtn = document.getElementById('createBtn');
    const progressContainer = document.getElementById('creationProgress');
    const progressFill = document.getElementById('progressFill');
    const statusText = document.getElementById('statusText');
    const progressPercent = document.getElementById('progressPercent');

    createBtn.disabled = true;
    progressContainer.style.display = 'block';

    try {
        // Simulate progress
        updateProgress(progressFill, progressPercent, statusText, 30, 'Initializing chatbot...');

        const response = await fetch(`${API_BASE}/chatbots/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: name,
                description: description,
                config: {}
            })
        });

        if (!response.ok) {
            throw new Error('Failed to create chatbot');
        }

        updateProgress(progressFill, progressPercent, statusText, 70, 'Setting up knowledge base...');

        await new Promise(resolve => setTimeout(resolve, 500));

        updateProgress(progressFill, progressPercent, statusText, 100, 'Chatbot created successfully!');

        const newBot = await response.json();

        await new Promise(resolve => setTimeout(resolve, 500));

        showToast(`Chatbot "${name}" created successfully!`, 'success');
        closeCreateModal();
        loadChatbots();

        // Show integration info
        setTimeout(() => {
            viewChatbotDetails(newBot.id);
        }, 500);

    } catch (error) {
        console.error('Error creating chatbot:', error);
        showToast('Failed to create chatbot', 'error');
    } finally {
        createBtn.disabled = false;
        progressContainer.style.display = 'none';
        progressFill.style.width = '0%';
    }
}

// Update progress bar
function updateProgress(fillElement, percentElement, textElement, percent, text) {
    fillElement.style.width = `${percent}%`;
    percentElement.textContent = `${percent}%`;
    textElement.textContent = text;
}

// Open upload modal
function openUploadModal(botId) {
    currentChatbotId = botId;
    selectedFiles = [];
    document.getElementById('uploadModal').classList.add('active');
    document.getElementById('fileList').innerHTML = '';
    document.getElementById('websiteUrl').value = '';
}

// Close upload modal
function closeUploadModal() {
    document.getElementById('uploadModal').classList.remove('active');
    currentChatbotId = null;
    selectedFiles = [];
}

// Setup drag and drop
function setupDragAndDrop() {
    const dropZone = document.getElementById('dropZone');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('dragging');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('dragging');
        });
    });

    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        handleFiles(files);
    });
}

// Handle selected files
function handleFiles(files) {
    selectedFiles = Array.from(files);
    renderFileList();
}

// Render file list
function renderFileList() {
    const fileList = document.getElementById('fileList');

    if (selectedFiles.length === 0) {
        fileList.innerHTML = '';
        return;
    }

    fileList.innerHTML = selectedFiles.map((file, index) => `
        <div class="file-item">
            <div class="file-info">
                <span class="file-icon">${getFileIcon(file.name)}</span>
                <div>
                    <div style="font-weight: 600;">${file.name}</div>
                    <div style="font-size: 0.85rem; color: #718096;">${formatFileSize(file.size)}</div>
                </div>
            </div>
            <button class="remove-file" onclick="removeFile(${index})">×</button>
        </div>
    `).join('');
}

// Get file icon based on extension
function getFileIcon(filename) {
    const ext = filename.split('.').pop().toLowerCase();
    const icons = {
        'pdf': '📕',
        'docx': '📘',
        'doc': '📘',
        'csv': '📊',
        'xlsx': '📊',
        'xls': '📊',
        'json': '📋',
        'txt': '📄'
    };
    return icons[ext] || '📄';
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Remove file from list
function removeFile(index) {
    selectedFiles.splice(index, 1);
    renderFileList();
}

// Upload files
async function uploadFiles() {
    if (selectedFiles.length === 0) {
        showToast('Please select files to upload', 'error');
        return;
    }

    const uploadBtn = document.getElementById('uploadBtn');
    const progressContainer = document.getElementById('uploadProgress');
    const progressFill = document.getElementById('uploadProgressFill');
    const statusText = document.getElementById('uploadStatusText');
    const progressPercent = document.getElementById('uploadProgressPercent');

    uploadBtn.disabled = true;
    progressContainer.style.display = 'block';

    try {
        for (let i = 0; i < selectedFiles.length; i++) {
            const file = selectedFiles[i];
            const formData = new FormData();
            formData.append('file', file);

            const percent = Math.round(((i + 1) / selectedFiles.length) * 100);
            updateProgress(progressFill, progressPercent, statusText, percent, `Uploading ${file.name}...`);

            const response = await fetch(`${API_BASE}/documents/${currentChatbotId}/upload`, {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`Failed to upload ${file.name}`);
            }

            await new Promise(resolve => setTimeout(resolve, 500));
        }

        showToast(`${selectedFiles.length} file(s) uploaded successfully!`, 'success');
        closeUploadModal();
        loadChatbots();

    } catch (error) {
        console.error('Error uploading files:', error);
        showToast('Failed to upload files', 'error');
    } finally {
        uploadBtn.disabled = false;
        progressContainer.style.display = 'none';
        progressFill.style.width = '0%';
    }
}

// Add website
async function addWebsite() {
    const url = document.getElementById('websiteUrl').value.trim();
    const crawlEntireSite = document.getElementById('crawlEntireSite').checked;
    const maxPages = parseInt(document.getElementById('maxPages').value) || 50;

    if (!url) {
        showToast('Please enter a website URL', 'error');
        return;
    }

    if (!currentChatbotId) {
        showToast('No chatbot selected', 'error');
        return;
    }

    const crawlMessage = crawlEntireSite
        ? `Crawling entire website (up to ${maxPages} pages)... This may take a while.`
        : 'Adding website content...';

    // Show crawl progress UI
    const crawlProgressDiv = document.getElementById('crawlProgress');
    const crawlLog = document.getElementById('crawlLog');
    const pagesCrawledSpan = document.getElementById('pagesCrawled');
    const maxPagesLimitSpan = document.getElementById('maxPagesLimit');
    const totalChunksSpan = document.getElementById('totalChunksProcessed');

    if (crawlEntireSite) {
        crawlProgressDiv.style.display = 'block';
        crawlLog.innerHTML = '<div style="color: #667eea;">🕷️ Starting website crawl...</div>';
        maxPagesLimitSpan.textContent = maxPages;
        pagesCrawledSpan.textContent = '0';
        totalChunksSpan.textContent = '0';

        // Simulate progress updates
        let simulatedPages = 0;
        let simulatedChunks = 0;
        const progressInterval = setInterval(() => {
            if (simulatedPages < maxPages) {
                simulatedPages++;
                pagesCrawledSpan.textContent = simulatedPages;
                simulatedChunks += Math.floor(Math.random() * 5) + 1;
                totalChunksSpan.textContent = simulatedChunks;

                const logEntry = `<div>📄 Crawling page ${simulatedPages}...</div>`;
                crawlLog.innerHTML += logEntry;
                crawlLog.scrollTop = crawlLog.scrollHeight;
            }
        }, 1500);

        window.currentCrawlInterval = progressInterval;
    } else {
        // Only show loading overlay for single page processing
        showLoading(crawlMessage);
    }

    try {
        const startTime = Date.now();

        const response = await fetch(`${API_BASE}/documents/${currentChatbotId}/website`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                url: url,
                crawl_entire_site: crawlEntireSite,
                max_pages: maxPages
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to add website');
        }

        const result = await response.json();
        const duration = ((Date.now() - startTime) / 1000).toFixed(1);

        // Stop progress simulation
        if (window.currentCrawlInterval) {
            clearInterval(window.currentCrawlInterval);
        }

        if (crawlEntireSite) {
            crawlLog.innerHTML += `<div style="color: #48bb78; font-weight: bold;">✅ Crawl complete! (${duration}s)</div>`;
            crawlLog.innerHTML += `<div style="color: #4a5568;">🎉 Check your terminal/console for detailed crawl log</div>`;

            setTimeout(() => {
                crawlProgressDiv.style.display = 'none';
            }, 5000);
        }

        const successMsg = crawlEntireSite
            ? `🎉 Website crawled successfully in ${duration}s! Check terminal for details.`
            : 'Website content added successfully!';

        showToast(successMsg, 'success');
        document.getElementById('websiteUrl').value = '';

        // Reload chatbot stats
        await loadChatbots();
        if (currentChatbotId) {
            await loadBotStats(currentChatbotId);
        }

    } catch (error) {
        console.error('Error adding website:', error);

        // Stop progress simulation
        if (window.currentCrawlInterval) {
            clearInterval(window.currentCrawlInterval);
        }

        if (crawlEntireSite) {
            crawlLog.innerHTML += `<div style="color: #f56565; font-weight: bold;">❌ Error: ${error.message}</div>`;
        }

        showToast(`Failed to add website: ${error.message}`, 'error');
    } finally {
        // Only hide loading if it was shown (single page mode)
        if (!crawlEntireSite) {
            hideLoading();
        }
    }
}

// View chatbot details
async function viewChatbotDetails(botId) {
    const bot = chatbots.find(b => b.id === botId);
    if (!bot) return;

    document.getElementById('detailsBotName').textContent = bot.name;
    document.getElementById('detailsBotId').value = bot.bot_id;
    document.getElementById('detailsDescription').textContent = bot.description || 'No description';

    // Load stats
    try {
        const response = await fetch(`${API_BASE}/chatbots/${botId}/stats`);
        if (response.ok) {
            const stats = await response.json();
            document.getElementById('detailsDocuments').textContent = stats.total_documents || 0;
            document.getElementById('detailsChunks').textContent = stats.total_chunks || 0;
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }

    // Generate integration code
    const integrationCode = `<!-- Cerebulb AI Chatbot Integration -->
<script src="${window.location.origin}/static/js/widget.js"></script>
<script>
  IntelliChatBot.config({
    apiUrl: '${window.location.origin}/api',
    botId: '${bot.bot_id}',
    title: '${bot.name}'
  });
</script>`;

    document.getElementById('integrationCode').value = integrationCode;
    document.getElementById('detailsModal').classList.add('active');
}

// Close details modal
function closeDetailsModal() {
    document.getElementById('detailsModal').classList.remove('active');
}

// Copy bot ID
function copyBotId() {
    const botId = document.getElementById('detailsBotId');
    botId.select();
    document.execCommand('copy');
    showToast('Bot ID copied to clipboard!', 'success');
}

// Copy integration code
function copyIntegrationCode() {
    const code = document.getElementById('integrationCode');
    code.select();
    document.execCommand('copy');
    showToast('Integration code copied to clipboard!', 'success');
}

// Toggle bot status
async function toggleBotStatus(botId, newStatus) {
    showLoading('Updating chatbot status...');

    try {
        const response = await fetch(`${API_BASE}/chatbots/${botId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                is_active: newStatus
            })
        });

        if (!response.ok) {
            throw new Error('Failed to update status');
        }

        showToast(`Chatbot ${newStatus ? 'activated' : 'paused'} successfully!`, 'success');
        loadChatbots();

    } catch (error) {
        console.error('Error updating status:', error);
        showToast('Failed to update status', 'error');
    } finally {
        hideLoading();
    }
}

// Delete chatbot
async function deleteChatbot(botId, botName) {
    if (!confirm(`Are you sure you want to delete "${botName}"? This action cannot be undone.`)) {
        return;
    }

    showLoading('Deleting chatbot...');

    try {
        const response = await fetch(`${API_BASE}/chatbots/${botId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete chatbot');
        }

        showToast(`Chatbot "${botName}" deleted successfully!`, 'success');
        loadChatbots();

    } catch (error) {
        console.error('Error deleting chatbot:', error);
        showToast('Failed to delete chatbot', 'error');
    } finally {
        hideLoading();
    }
}

// Show toast notification
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;

    const icons = {
        success: '✅',
        error: '❌',
        info: 'ℹ️'
    };

    const titles = {
        success: 'Success',
        error: 'Error',
        info: 'Info'
    };

    toast.innerHTML = `
        <div class="toast-icon">${icons[type]}</div>
        <div class="toast-content">
            <div class="toast-title">${titles[type]}</div>
            <div class="toast-message">${message}</div>
        </div>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Show loading overlay
function showLoading(message = 'Please wait...') {
    document.getElementById('loadingMessage').textContent = message;
    document.getElementById('loadingOverlay').classList.add('active');
}

// Hide loading overlay
function hideLoading() {
    document.getElementById('loadingOverlay').classList.remove('active');
}
