/**
 * 通讯录管理 - 前端交互逻辑
 */

// ==================== 全局状态 ====================
const state = {
    contacts: [],
    editingId: null       // 当前编辑的联系人ID
};

// API 基础URL
const API_BASE_URL = '/api';

// ==================== DOM 元素 ====================
const elements = {
    addContactBtn: document.querySelector('#addContactBtn'),
    contactTableBody: document.querySelector('#contactTableBody'),
    contactTable: document.querySelector('#contactTable'),
    emptyState: document.querySelector('#emptyState'),
    // 弹窗相关
    modalOverlay: document.querySelector('#modalOverlay'),
    modalTitle: document.querySelector('#modalTitle'),
    modalCloseBtn: document.querySelector('#modalClose'),
    modalCancelBtn: document.querySelector('#modalCancel'),
    modalSaveBtn: document.querySelector('#modalSave'),
    // 表单输入
    inputName: document.querySelector('#inputName'),
    inputPhone: document.querySelector('#inputPhone'),
    inputQQ: document.querySelector('#inputQQ'),
    inputEmail: document.querySelector('#inputEmail'),
    inputAddress: document.querySelector('#inputAddress'),
    inputNote: document.querySelector('#inputNote')
};

// ==================== 初始化 ====================
document.addEventListener('DOMContentLoaded', async () => {
    bindEventListeners();
    await loadContacts();
});

function bindEventListeners() {
    // 新增按钮
    elements.addContactBtn.addEventListener('click', openAddModal);

    // 弹窗关闭（仅通过关闭按钮和取消按钮）
    elements.modalCloseBtn.addEventListener('click', closeModal);
    elements.modalCancelBtn.addEventListener('click', closeModal);

    // 保存
    elements.modalSaveBtn.addEventListener('click', saveContact);
}

// ==================== 数据加载 ====================

async function loadContacts() {
    try {
        const url = `${API_BASE_URL}/contacts`;
        const response = await fetch(url);
        const result = await response.json();

        if (result.code !== 200) {
            throw new Error(result.message || '加载数据失败');
        }

        state.contacts = result.data || [];
        renderTable();
        toggleEmptyState();

    } catch (error) {
        console.error('加载联系人列表失败:', error);
        showError('加载联系人列表失败');
    }
}

// ==================== 表格渲染 ====================

function renderTable() {
    elements.contactTableBody.innerHTML = '';

    state.contacts.forEach(contact => {
        const row = document.createElement('tr');

        row.innerHTML = `
            <td>${contact.id}</td>
            <td><strong>${escapeHtml(contact.name)}</strong></td>
            <td>${escapeHtml(contact.phone)}</td>
            <td>${escapeHtml(contact.qq || '-')}</td>
            <td>${escapeHtml(contact.email || '-')}</td>
            <td class="text-muted">${escapeHtml(contact.address || '-')}</td>
            <td class="text-muted">${escapeHtml(contact.note || '-')}</td>
            <td>
                <div class="actions">
                    <button class="btn btn-edit" data-edit="${contact.id}">✏️ 编辑</button>
                    <button class="btn btn-delete" data-delete="${contact.id}">🗑️ 删除</button>
                </div>
            </td>
        `;

        // 编辑按钮事件
        const editBtn = row.querySelector('[data-edit]');
        editBtn.addEventListener('click', () => openEditModal(contact.id));

        // 删除按钮事件
        const deleteBtn = row.querySelector('[data-delete]');
        deleteBtn.addEventListener('click', () => deleteContact(contact.id));

        elements.contactTableBody.appendChild(row);
    });
}

function toggleEmptyState() {
    if (state.contacts.length === 0) {
        elements.contactTable.style.display = 'none';
        elements.emptyState.style.display = 'flex';
    } else {
        elements.contactTable.style.display = '';
        elements.emptyState.style.display = 'none';
    }
}

// ==================== 弹窗管理 ====================

function openAddModal() {
    state.editingId = null;
    elements.modalTitle.textContent = '新增联系人';
    clearForm();
    elements.modalOverlay.classList.add('show');
}

async function openEditModal(contactId) {
    state.editingId = contactId;
    elements.modalTitle.textContent = '编辑联系人';
    clearForm();
    elements.modalOverlay.classList.add('show');

    try {
        const response = await fetch(`${API_BASE_URL}/contacts/${contactId}`);
        const result = await response.json();

        if (result.code !== 200) {
            throw new Error(result.message || '查询联系人失败');
        }

        const contact = result.data;
        elements.inputName.value = contact.name || '';
        elements.inputPhone.value = contact.phone || '';
        elements.inputQQ.value = contact.qq || '';
        elements.inputEmail.value = contact.email || '';
        elements.inputAddress.value = contact.address || '';
        elements.inputNote.value = contact.note || '';

    } catch (error) {
        console.error('查询联系人详情失败:', error);
        showError('查询联系人详情失败');
        closeModal();
    }
}

function closeModal() {
    elements.modalOverlay.classList.remove('show');
    state.editingId = null;
    clearForm();
}

function clearForm() {
    elements.inputName.value = '';
    elements.inputPhone.value = '';
    elements.inputQQ.value = '';
    elements.inputEmail.value = '';
    elements.inputAddress.value = '';
    elements.inputNote.value = '';
}

// ==================== 保存（新增/编辑） ====================

async function saveContact() {
    const name = elements.inputName.value.trim();
    const phone = elements.inputPhone.value.trim();

    // 表单验证
    if (!name) {
        showToast('请输入姓名', 'warn');
        elements.inputName.focus();
        return;
    }
    if (!phone) {
        showToast('请输入手机号', 'warn');
        elements.inputPhone.focus();
        return;
    }

    const data = {
        name: name,
        phone: phone,
        qq: elements.inputQQ.value.trim() || null,
        email: elements.inputEmail.value.trim() || null,
        address: elements.inputAddress.value.trim() || null,
        note: elements.inputNote.value.trim() || null
    };

    try {
        let url = `${API_BASE_URL}/contacts`;
        let method = 'POST';

        if (state.editingId) {
            data.id = state.editingId;
            method = 'PUT';
        }

        const response = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.code !== 200) {
            throw new Error(result.message || '操作失败');
        }

        const wasEditing = state.editingId;
        closeModal();

        await loadContacts();


        const actionMsg = wasEditing ? '📝 联系人更新成功' : '✨ 联系人新增成功';
        showToast(actionMsg, 'success');

    } catch (error) {
        console.error('保存联系人失败:', error);
        showError('保存联系人失败: ' + error.message);
    }
}

// ==================== 删除 ====================

async function deleteContact(contactId) {
    if (!confirm('确定要删除该联系人吗？此操作不可恢复。')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/contacts/${contactId}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (result.code !== 200) {
            throw new Error(result.message || '删除失败');
        }

        await loadContacts();

        showToast('🗑️ 联系人已删除', 'success');

    } catch (error) {
        console.error('删除联系人失败:', error);
        showError('删除联系人失败');
    }
}

// ==================== 工具函数 ====================

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Toast 通知
 * @param {string} message - 消息内容
 * @param {'success'|'error'|'info'|'warn'} type - 类型
 */
function showToast(message, type = 'info') {
    const container = document.querySelector('#toastContainer');
    if (!container) return;

    const icons = { success: '✅', error: '❌', info: 'ℹ️', warn: '⚠️' };
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span class="toast-icon">${icons[type] || icons.info}</span>${escapeHtml(message)}`;
    container.appendChild(toast);

    // 3秒后自动移除
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, 3000);
}

function showError(message) {
    showToast(message, 'error');
}
