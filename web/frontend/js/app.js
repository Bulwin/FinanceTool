// Модальные окна
const modals = {
    companies: document.getElementById('companiesModal'),
    documents: document.getElementById('documentsModal'),
    tasks: document.getElementById('tasksModal'),
    settings: document.getElementById('settingsModal'),
    reminder: document.getElementById('reminderModal')
};

// Состояние
let isRunning = false;
let currentReminderTask = null;

// Инициализация
document.addEventListener('DOMContentLoaded', () => {
    initButtons();
    initModals();
    initWebSocket();
});

function initButtons() {
    document.getElementById('toggleBtn').addEventListener('click', toggleProcessor);
    document.getElementById('companiesBtn').addEventListener('click', () => openModal('companies'));
    document.getElementById('documentsBtn').addEventListener('click', () => openModal('documents'));
    document.getElementById('tasksBtn').addEventListener('click', () => openModal('tasks'));
    document.getElementById('settingsBtn').addEventListener('click', () => openModal('settings'));
    document.getElementById('resetBtn').addEventListener('click', resetProcessor);
    
    // Компании
    document.getElementById('addCompanyBtn').addEventListener('click', addCompany);
    
    // Документы
    document.getElementById('addDocumentBtn').addEventListener('click', addDocument);
    
    // Задачи
    document.getElementById('showCompleted').addEventListener('change', loadTasks);
    
    // Настройки
    document.getElementById('saveSettingsBtn').addEventListener('click', saveSettings);
    
    // Напоминание
    document.getElementById('sendReminderBtn').addEventListener('click', sendReminder);
}

function initModals() {
    // Закрытие модальных окон
    document.querySelectorAll('.close').forEach(btn => {
        btn.addEventListener('click', function() {
            this.closest('.modal').style.display = 'none';
        });
    });
    
    // Закрытие по клику вне модального окна
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });
}

function initWebSocket() {
    wsClient.connect();
    
    wsClient.on('status_update', (data) => {
        updateStatus(data.message);
    });
    
    wsClient.on('tasks_updated', () => {
        if (modals.tasks.style.display === 'block') {
            loadTasks();
        }
    });
    
    wsClient.on('companies_updated', () => {
        if (modals.companies.style.display === 'block') {
            loadCompanies();
        }
    });
    
    wsClient.on('documents_updated', () => {
        if (modals.documents.style.display === 'block') {
            loadDocuments();
        }
    });
}

function openModal(type) {
    modals[type].style.display = 'block';
    
    switch(type) {
        case 'companies':
            loadCompanies();
            break;
        case 'documents':
            loadDocuments();
            break;
        case 'tasks':
            loadTasks();
            break;
        case 'settings':
            loadSettings();
            break;
    }
}

function updateStatus(message) {
    document.getElementById('statusText').textContent = message;
}

// Процессор
async function toggleProcessor() {
    const btn = document.getElementById('toggleBtn');
    
    if (!isRunning) {
        btn.disabled = true;
        btn.style.opacity = '0.6';
        btn.style.cursor = 'not-allowed';
        
        try {
            const result = await API.startProcessor();
            if (result.success) {
                isRunning = true;
                btn.textContent = 'Стоп';
                btn.style.background = '#dc3545';
                btn.disabled = false;
                btn.style.opacity = '1';
                btn.style.cursor = 'pointer';
            } else {
                btn.disabled = false;
                btn.style.opacity = '1';
                btn.style.cursor = 'pointer';
                alert(result.message || 'Не удалось запустить мониторинг');
            }
        } catch (e) {
            btn.disabled = false;
            btn.style.opacity = '1';
            btn.style.cursor = 'pointer';
            alert('Ошибка: ' + e.message);
        }
    } else {
        try {
            await API.stopProcessor();
            isRunning = false;
            btn.textContent = 'Старт';
            btn.style.background = '#667eea';
        } catch (e) {
            alert('Ошибка: ' + e.message);
        }
    }
}

async function resetProcessor() {
    if (!confirm('Сбросить все обработанные треды и задачи?')) return;
    
    try {
        const result = await API.resetProcessor();
        if (result.success) {
            alert('Список обработанных тредов сброшен');
            if (modals.tasks.style.display === 'block') {
                loadTasks();
            }
        } else {
            alert('Не удалось сбросить список');
        }
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

// Компании
async function loadCompanies() {
    try {
        const companies = await API.getCompanies();
        const list = document.getElementById('companiesList');
        list.innerHTML = '';
        
        Object.entries(companies).forEach(([name, folderId]) => {
            const item = document.createElement('div');
            item.className = 'list-item';
            item.innerHTML = `
                <div class="list-item-content">
                    <strong>${name}</strong><br>
                    <small>${folderId}</small>
                </div>
                <div class="list-item-actions">
                    <button class="btn-small btn-danger" onclick="deleteCompany('${name}')">Удалить</button>
                </div>
            `;
            list.appendChild(item);
        });
    } catch (e) {
        alert('Ошибка загрузки компаний: ' + e.message);
    }
}

async function addCompany() {
    const name = document.getElementById('companyName').value.trim();
    const folderId = document.getElementById('companyFolderId').value.trim();
    
    if (!name || !folderId) {
        alert('Заполните все поля');
        return;
    }
    
    try {
        await API.addCompany(name, folderId);
        document.getElementById('companyName').value = '';
        document.getElementById('companyFolderId').value = '';
        loadCompanies();
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

async function deleteCompany(name) {
    if (!confirm(`Удалить компанию "${name}"?`)) return;
    
    try {
        await API.deleteCompany(name);
        loadCompanies();
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

// Документы
async function loadDocuments() {
    try {
        const documents = await API.getDocuments();
        const list = document.getElementById('documentsList');
        list.innerHTML = '';
        
        Object.entries(documents).forEach(([type, mapping]) => {
            const item = document.createElement('div');
            item.className = 'list-item';
            item.innerHTML = `
                <div class="list-item-content">
                    <strong>${type}</strong> → ${mapping}
                </div>
                <div class="list-item-actions">
                    <button class="btn-small btn-danger" onclick="deleteDocument('${type}')">Удалить</button>
                </div>
            `;
            list.appendChild(item);
        });
    } catch (e) {
        alert('Ошибка загрузки документов: ' + e.message);
    }
}

async function addDocument() {
    const type = document.getElementById('docType').value.trim();
    const mapping = document.getElementById('docMapping').value.trim();
    
    if (!type || !mapping) {
        alert('Заполните все поля');
        return;
    }
    
    try {
        await API.addDocument(type, mapping);
        document.getElementById('docType').value = '';
        document.getElementById('docMapping').value = '';
        loadDocuments();
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

async function deleteDocument(type) {
    if (!confirm(`Удалить тип документа "${type}"?`)) return;
    
    try {
        await API.deleteDocument(type);
        loadDocuments();
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

// Задачи
async function loadTasks() {
    try {
        const includeCompleted = document.getElementById('showCompleted').checked;
        const tasks = await API.getTasks(includeCompleted);
        const list = document.getElementById('tasksList');
        list.innerHTML = '';
        
        if (tasks.length === 0) {
            list.innerHTML = '<p style="text-align: center; color: #999;">Нет задач</p>';
            return;
        }
        
        const table = document.createElement('table');
        table.className = 'tasks-table';
        
        // Заголовок таблицы
        table.innerHTML = `
            <thead>
                <tr>
                    <th>Компания</th>
                    <th>Контрагент</th>
                    <th>Тип</th>
                    <th>Период</th>
                    <th>Ответственный</th>
                    <th>Статус</th>
                    <th>Действия</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;
        
        const tbody = table.querySelector('tbody');
        
        tasks.forEach(task => {
            const statusClass = task.status === 'Завершена' ? 'status-completed' : 
                              task.status.includes('Ошибка') ? 'status-error' : 'status-working';
            
            let actions = '';
            if (task.status !== 'Завершена') {
                actions = `
                    <button class="btn-small btn-success" onclick="completeTask('${task.thread_id}')">✓</button>
                    <button class="btn-small btn-info" onclick="openReminder('${task.thread_id}', '${task.responsible}')">🔔</button>
                `;
            }
            
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${task.company}</td>
                <td>${task.contractor}</td>
                <td>${task.doc_type}</td>
                <td>${task.period}</td>
                <td>${task.responsible || '-'}</td>
                <td><span class="task-status ${statusClass}">${task.status}</span></td>
                <td class="task-actions">${actions}</td>
            `;
            tbody.appendChild(row);
        });
        
        list.appendChild(table);
    } catch (e) {
        alert('Ошибка загрузки задач: ' + e.message);
    }
}

async function completeTask(threadId) {
    try {
        await API.completeTask(threadId);
        loadTasks();
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

function openReminder(threadId, responsible) {
    currentReminderTask = { threadId, responsible };
    modals.reminder.style.display = 'block';
    document.getElementById('reminderText').value = '';
}

async function sendReminder() {
    const text = document.getElementById('reminderText').value.trim();
    if (!text) {
        alert('Введите текст напоминания');
        return;
    }
    
    try {
        const result = await API.sendReminder(
            currentReminderTask.threadId,
            currentReminderTask.responsible,
            text
        );
        
        if (result.success) {
            alert('Напоминание отправлено');
            modals.reminder.style.display = 'none';
        } else {
            alert('Не удалось отправить напоминание');
        }
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}

// Настройки
async function loadSettings() {
    try {
        const config = await API.getSlackConfig();
        document.getElementById('slackToken').value = config.bot_token || '';
        document.getElementById('slackChannel').value = config.channel || '';
        document.getElementById('teamDomain').value = config.team_domain || 'app';
        document.getElementById('autoCheck').checked = config.auto_check || false;
        document.getElementById('checkInterval').value = config.check_interval || 60;
        document.getElementById('checkReactions').checked = config.check_reactions || false;
    } catch (e) {
        alert('Ошибка загрузки настроек: ' + e.message);
    }
}

async function saveSettings() {
    const config = {
        bot_token: document.getElementById('slackToken').value.trim(),
        channel: document.getElementById('slackChannel').value.trim(),
        team_domain: document.getElementById('teamDomain').value.trim() || 'app',
        auto_check: document.getElementById('autoCheck').checked,
        check_interval: parseInt(document.getElementById('checkInterval').value),
        check_reactions: document.getElementById('checkReactions').checked
    };
    
    if (!config.bot_token || !config.channel) {
        alert('Заполните обязательные поля');
        return;
    }
    
    try {
        await API.updateSlackConfig(config);
        alert('Настройки сохранены');
        modals.settings.style.display = 'none';
    } catch (e) {
        alert('Ошибка: ' + e.message);
    }
}
