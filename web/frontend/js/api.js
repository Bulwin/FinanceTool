const API_BASE = '/api';
const API_URL = 'http://localhost:8000';

function getHeaders(includeAuth = true) {
    const headers = {
        'Content-Type': 'application/json'
    };
    
    if (includeAuth && typeof getToken === 'function') {
        const token = getToken();
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
    }
    
    return headers;
}

const API = {
    // Компании
    async getCompanies() {
        const res = await fetch(`${API_BASE}/companies`, {
            headers: getHeaders()
        });
        return res.json();
    },

    async addCompany(name, folderId) {
        const res = await fetch(`${API_BASE}/companies`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ name, folder_id: folderId })
        });
        return res.json();
    },

    async deleteCompany(name) {
        const res = await fetch(`${API_BASE}/companies/${encodeURIComponent(name)}`, {
            method: 'DELETE',
            headers: getHeaders()
        });
        return res.json();
    },

    // Документы
    async getDocuments() {
        const res = await fetch(`${API_BASE}/documents`, {
            headers: getHeaders()
        });
        return res.json();
    },

    async addDocument(type, mapping) {
        const res = await fetch(`${API_BASE}/documents`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ type, mapping })
        });
        return res.json();
    },

    async deleteDocument(type) {
        const res = await fetch(`${API_BASE}/documents/${encodeURIComponent(type)}`, {
            method: 'DELETE',
            headers: getHeaders()
        });
        return res.json();
    },

    // Задачи
    async getTasks(includeCompleted = false) {
        const res = await fetch(`${API_BASE}/tasks?include_completed=${includeCompleted}`, {
            headers: getHeaders()
        });
        return res.json();
    },

    async completeTask(threadId) {
        const res = await fetch(`${API_BASE}/tasks/${encodeURIComponent(threadId)}/complete`, {
            method: 'PUT',
            headers: getHeaders()
        });
        return res.json();
    },

    async sendReminder(threadId, responsible, text) {
        const res = await fetch(`${API_BASE}/tasks/${encodeURIComponent(threadId)}/remind`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify({ responsible, text })
        });
        return res.json();
    },

    // Slack настройки
    async getSlackConfig() {
        const res = await fetch(`${API_BASE}/slack/config`, {
            headers: getHeaders()
        });
        return res.json();
    },

    async updateSlackConfig(config) {
        const res = await fetch(`${API_BASE}/slack/config`, {
            method: 'POST',
            headers: getHeaders(),
            body: JSON.stringify(config)
        });
        return res.json();
    },

    // Процессор
    async startProcessor() {
        const res = await fetch(`${API_BASE}/processor/start`, {
            method: 'POST',
            headers: getHeaders()
        });
        return res.json();
    },

    async stopProcessor() {
        const res = await fetch(`${API_BASE}/processor/stop`, {
            method: 'POST',
            headers: getHeaders()
        });
        return res.json();
    },

    async resetProcessor() {
        const res = await fetch(`${API_BASE}/processor/reset`, {
            method: 'POST',
            headers: getHeaders()
        });
        return res.json();
    },

    async getProcessorStatus() {
        const res = await fetch(`${API_BASE}/processor/status`, {
            headers: getHeaders()
        });
        return res.json();
    }
};
