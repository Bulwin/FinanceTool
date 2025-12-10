// dashboard.js - Управление dashboard

document.addEventListener('DOMContentLoaded', () => {
    const user = getUser();
    
    if (!user) {
        window.location.href = '/login.html';
        return;
    }
    
    // Отображаем информацию о пользователе
    document.getElementById('userName').textContent = user.username;
    const roleBadge = document.getElementById('userRole');
    roleBadge.textContent = user.role === 'admin' ? 'Администратор' : 'Пользователь';
    if (user.role === 'admin') {
        roleBadge.classList.add('admin');
        document.getElementById('adminPanelBtn').style.display = 'block';
    }
    
    // Загружаем проекты пользователя
    loadUserProjects(user);
    
    // Выпадающее меню пользователя
    setupUserMenu();
    
    // Выход
    document.getElementById('logoutBtn').addEventListener('click', logout);
    
    // Смена пароля
    setupChangePassword();
    
    // Панель админа
    if (user.role === 'admin') {
        setupAdminPanel();
    }
    
    // Проверяем, нужно ли показать окно смены пароля
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('change_password') === '1') {
        document.getElementById('changePasswordModal').style.display = 'block';
    }
});

function setupUserMenu() {
    const userToggle = document.getElementById('userToggle');
    const userDropdown = document.getElementById('userDropdown');
    
    // Переключение выпадающего меню
    userToggle.addEventListener('click', (e) => {
        e.stopPropagation();
        userDropdown.classList.toggle('show');
    });
    
    // Закрытие при клике вне меню
    document.addEventListener('click', (e) => {
        if (!userToggle.contains(e.target) && !userDropdown.contains(e.target)) {
            userDropdown.classList.remove('show');
        }
    });
    
    // Закрытие при выборе пункта
    userDropdown.querySelectorAll('.user-dropdown-item').forEach(item => {
        item.addEventListener('click', () => {
            userDropdown.classList.remove('show');
        });
    });
}

function loadUserProjects(user) {
    const projectTabs = document.getElementById('projectTabs');
    projectTabs.innerHTML = '';
    
    // Маппинг проектов
    const projectNames = {
        'docs_packer': 'Docs Packer',
        'invoice_packer': 'Invoice Packer'
    };
    
    // Админам доступны все проекты
    const availableProjects = user.role === 'admin' 
        ? ['docs_packer', 'invoice_packer'] 
        : user.projects;
    
    // Создаем табы для доступных проектов
    availableProjects.forEach((project, index) => {
        const tab = document.createElement('button');
        tab.className = 'project-tab';
        if (index === 0) tab.classList.add('active');
        tab.textContent = projectNames[project] || project;
        tab.dataset.project = project;
        
        tab.addEventListener('click', () => switchProject(project));
        projectTabs.appendChild(tab);
    });
    
    // Показываем первый проект
    if (availableProjects.length > 0) {
        switchProject(availableProjects[0]);
    }
}

function switchProject(projectName) {
    // Переключаем табы
    document.querySelectorAll('.project-tab').forEach(tab => {
        tab.classList.remove('active');
        if (tab.dataset.project === projectName) {
            tab.classList.add('active');
        }
    });
    
    // Переключаем контент
    document.querySelectorAll('.project-content').forEach(content => {
        content.classList.remove('active');
    });
    
    const content = document.getElementById(`${projectName}_content`);
    if (content) {
        content.classList.add('active');
    }
}

function setupChangePassword() {
    const modal = document.getElementById('changePasswordModal');
    const btn = document.getElementById('changePasswordBtn');
    const closeBtn = modal.querySelector('.close');
    const saveBtn = document.getElementById('savePasswordBtn');
    
    btn.addEventListener('click', () => modal.style.display = 'block');
    closeBtn.addEventListener('click', () => modal.style.display = 'none');
    
    saveBtn.addEventListener('click', async () => {
        const oldPassword = document.getElementById('oldPassword').value;
        const newPassword = document.getElementById('newPassword').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        
        if (!oldPassword || !newPassword || !confirmPassword) {
            alert('Заполните все поля');
            return;
        }
        
        if (newPassword !== confirmPassword) {
            alert('Новые пароли не совпадают');
            return;
        }
        
        try {
            const response = await fetch(`${API_URL}/api/auth/change-password`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${getToken()}`
                },
                body: JSON.stringify({
                    old_password: oldPassword,
                    new_password: newPassword
                })
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail);
            }
            
            alert('Пароль успешно изменен');
            modal.style.display = 'none';
            
            // Очищаем поля
            document.getElementById('oldPassword').value = '';
            document.getElementById('newPassword').value = '';
            document.getElementById('confirmPassword').value = '';
            
        } catch (error) {
            alert(error.message);
        }
    });
}

function setupAdminPanel() {
    const modal = document.getElementById('adminModal');
    const btn = document.getElementById('adminPanelBtn');
    const closeBtn = modal.querySelector('.close');
    const createBtn = document.getElementById('createUserBtn');
    
    btn.addEventListener('click', () => {
        modal.style.display = 'block';
        loadUsers();
        loadProjects();
    });
    
    closeBtn.addEventListener('click', () => modal.style.display = 'none');
    
    createBtn.addEventListener('click', createUser);
}

async function loadUsers() {
    try {
        const response = await fetch(`${API_URL}/api/admin/users`, {
            headers: {
                'Authorization': `Bearer ${getToken()}`
            }
        });
        
        const users = await response.json();
        displayUsers(users);
    } catch (error) {
        console.error('Ошибка загрузки пользователей:', error);
    }
}

async function loadProjects() {
    try {
        const response = await fetch(`${API_URL}/api/admin/projects`, {
            headers: {
                'Authorization': `Bearer ${getToken()}`
            }
        });
        
        window.availableProjects = await response.json();
    } catch (error) {
        console.error('Ошибка загрузки проектов:', error);
    }
}

async function displayUsers(users) {
    const usersList = document.getElementById('usersList');
    usersList.innerHTML = '<h3 style="margin-top: 20px;">Пользователи</h3>';
    
    // Загружаем проекты если еще не загружены
    if (!window.availableProjects) {
        await loadProjects();
    }
    
    users.forEach(user => {
        const userDiv = document.createElement('div');
        userDiv.className = 'list-item';
        
        const projectsHtml = window.availableProjects ? window.availableProjects.map(project => `
            <label style="margin-right: 15px; display: inline-block;">
                <input type="checkbox" 
                       data-user-id="${user.id}" 
                       data-project="${project.name}"
                       ${user.projects && user.projects.includes(project.name) ? 'checked' : ''}
                       onchange="updateUserProjects(${user.id})">
                ${project.display_name}
            </label>
        `).join('') : '<p style="color: #999;">Загрузка проектов...</p>';
        
        userDiv.innerHTML = `
            <div style="flex: 1;">
                <strong>${user.username}</strong>
                <span style="color: #666; margin-left: 10px;">${user.role === 'admin' ? 'Администратор' : 'Пользователь'}</span>
                ${user.email ? `<br><small>${user.email}</small>` : ''}
                <div style="margin-top: 10px;">
                    <strong>Доступ к проектам:</strong><br>
                    ${projectsHtml}
                </div>
            </div>
            <div style="display: flex; gap: 10px;">
                <button onclick="resetUserPassword(${user.id}, '${user.username}')" class="btn btn-success btn-small">Сбросить пароль</button>
                <button onclick="deleteUser(${user.id}, '${user.username}')" class="btn btn-danger btn-small">Удалить</button>
            </div>
        `;
        usersList.appendChild(userDiv);
    });
}

async function createUser() {
    const username = document.getElementById('newUsername').value;
    const email = document.getElementById('newEmail').value;
    const role = document.getElementById('newRole').value;
    
    if (!username) {
        alert('Введите имя пользователя');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/admin/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${getToken()}`
            },
            body: JSON.stringify({ username, email, role })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail);
        }
        
        // Показываем временный пароль
        alert(`Пользователь создан!\n\nИмя: ${username}\nВременный пароль: ${data.temporary_password}\n\nСохраните этот пароль и передайте пользователю.`);
        
        // Очищаем поля
        document.getElementById('newUsername').value = '';
        document.getElementById('newEmail').value = '';
        
        // Обновляем список
        loadUsers();
        
    } catch (error) {
        alert(error.message);
    }
}

async function updateUserProjects(userId) {
    const checkboxes = document.querySelectorAll(`input[data-user-id="${userId}"]`);
    const projects = Array.from(checkboxes)
        .filter(cb => cb.checked)
        .map(cb => cb.dataset.project);
    
    try {
        await fetch(`${API_URL}/api/admin/users/${userId}/projects`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${getToken()}`
            },
            body: JSON.stringify({ projects })
        });
    } catch (error) {
        alert('Ошибка обновления доступов');
    }
}

async function resetUserPassword(userId, username) {
    if (!confirm(`Сбросить пароль пользователю ${username}?\n\nБудет сгенерирован новый временный пароль.`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/admin/users/${userId}/reset-password`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${getToken()}`
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail);
        }
        
        const data = await response.json();
        
        // Показываем новый пароль
        alert(`Пароль сброшен!\n\nПользователь: ${data.username}\nНовый временный пароль: ${data.temporary_password}\n\nСохраните этот пароль и передайте пользователю.\nПри следующем входе пользователь должен будет сменить пароль.`);
        
    } catch (error) {
        alert(error.message);
    }
}

async function deleteUser(userId, username) {
    if (!confirm(`Удалить пользователя ${username}?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/admin/users/${userId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${getToken()}`
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail);
        }
        
        loadUsers();
    } catch (error) {
        alert(error.message);
    }
}
