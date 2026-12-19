/* ============================================
   CAFE MANAGEMENT SYSTEM — Main JS
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {
    initSidebar();
    initToasts();
    initDeleteConfirm();
});

/* ── Sidebar Toggle (Mobile) ── */
function initSidebar() {
    const toggle = document.getElementById('menu-toggle');
    const sidebar = document.querySelector('.sidebar');
    if (toggle && sidebar) {
        toggle.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
        // Close sidebar on outside click
        document.addEventListener('click', (e) => {
            if (sidebar.classList.contains('active') &&
                !sidebar.contains(e.target) &&
                !toggle.contains(e.target)) {
                sidebar.classList.remove('active');
            }
        });
    }
}

/* ── Toast Auto-dismiss ── */
function initToasts() {
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(toast => {
        toast.addEventListener('click', () => toast.remove());
        setTimeout(() => toast.remove(), 5000);
    });
}

/* ── Delete Confirmation ── */
function initDeleteConfirm() {
    document.querySelectorAll('.delete-form').forEach(form => {
        form.addEventListener('submit', (e) => {
            if (!confirm('Are you sure you want to delete this? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });
}

/* ── CSRF Token Helper ── */
function getCSRFToken() {
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
}

/* ── Show Toast Programmatically ── */
function showToast(message, type = 'success') {
    const container = document.querySelector('.messages-container') || createToastContainer();
    const icons = {
        success: '✓',
        error: '✕',
        info: 'ℹ',
        warning: '⚠'
    };
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${icons[type] || ''}</span> ${message}`;
    container.appendChild(toast);
    toast.addEventListener('click', () => toast.remove());
    setTimeout(() => toast.remove(), 5000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'messages-container';
    document.body.appendChild(container);
    return container;
}


/* ============================================
   POS CART SYSTEM
   ============================================ */

class POSCart {
    constructor() {
        this.items = [];
        this.render();
    }

    addItem(id, name, price) {
        const existing = this.items.find(i => i.id === id);
        if (existing) {
            existing.quantity++;
        } else {
            this.items.push({ id, name, price: parseFloat(price), quantity: 1 });
        }
        this.render();
    }

    removeItem(id) {
        this.items = this.items.filter(i => i.id !== id);
        this.render();
    }

    updateQuantity(id, delta) {
        const item = this.items.find(i => i.id === id);
        if (item) {
            item.quantity += delta;
            if (item.quantity <= 0) {
                this.removeItem(id);
                return;
            }
        }
        this.render();
    }

    getTotal() {
        return this.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    }

    getItemCount() {
        return this.items.reduce((sum, item) => sum + item.quantity, 0);
    }

    render() {
        const cartItems = document.getElementById('cart-items');
        const cartTotal = document.getElementById('cart-total');
        const cartCount = document.getElementById('cart-count');
        const cartEmpty = document.getElementById('cart-empty');
        const cartContent = document.getElementById('cart-content');

        if (!cartItems) return;

        if (this.items.length === 0) {
            if (cartEmpty) cartEmpty.style.display = 'flex';
            if (cartContent) cartContent.style.display = 'none';
        } else {
            if (cartEmpty) cartEmpty.style.display = 'none';
            if (cartContent) cartContent.style.display = 'flex';

            cartItems.innerHTML = this.items.map(item => `
                <div class="pos-cart-item">
                    <div class="pos-cart-item-info">
                        <div class="pos-cart-item-name">${item.name}</div>
                        <div class="pos-cart-item-price">₹${item.price.toFixed(2)}</div>
                    </div>
                    <div class="pos-cart-item-controls">
                        <button class="pos-qty-btn" onclick="cart.updateQuantity(${item.id}, -1)">−</button>
                        <span class="pos-cart-item-qty">${item.quantity}</span>
                        <button class="pos-qty-btn" onclick="cart.updateQuantity(${item.id}, 1)">+</button>
                    </div>
                    <span class="pos-cart-item-subtotal">₹${(item.price * item.quantity).toFixed(2)}</span>
                    <button class="pos-cart-remove" onclick="cart.removeItem(${item.id})">✕</button>
                </div>
            `).join('');
        }

        if (cartTotal) cartTotal.textContent = `₹${this.getTotal().toFixed(2)}`;
        if (cartCount) cartCount.textContent = this.getItemCount();
    }

    async submitOrder() {
        if (this.items.length === 0) {
            showToast('Cart is empty!', 'warning');
            return;
        }

        const tableSelect = document.getElementById('order-table');
        const typeSelect = document.getElementById('order-type');
        const notesInput = document.getElementById('order-notes');

        const data = {
            table_id: tableSelect ? tableSelect.value : null,
            order_type: typeSelect ? typeSelect.value : 'dine_in',
            notes: notesInput ? notesInput.value : '',
            items: this.items.map(i => ({ id: i.id, quantity: i.quantity }))
        };

        try {
            const response = await fetch(window.location.href, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCSRFToken(),
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                showToast(`Order #${result.order_id} placed successfully!`, 'success');
                setTimeout(() => {
                    window.location.href = `/orders/${result.order_id}/`;
                }, 1000);
            } else {
                showToast(result.error || 'Failed to place order', 'error');
            }
        } catch (error) {
            showToast('Network error. Please try again.', 'error');
        }
    }
}

/* ── POS Category Filter ── */
function filterPOSCategory(category) {
    document.querySelectorAll('.pos-category-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.category === category || (!category && !btn.dataset.category));
    });

    document.querySelectorAll('.pos-item').forEach(item => {
        if (!category || category === 'all') {
            item.style.display = '';
        } else {
            item.style.display = item.dataset.category === category ? '' : 'none';
        }
    });
}

/* ── Chart Initialization Helpers ── */
function createLineChart(canvasId, labels, data, label = 'Revenue', color = '#6366f1') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                borderColor: color,
                backgroundColor: color + '20',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: color,
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
            }]
        },
        options: getChartOptions()
    });
}

function createBarChart(canvasId, labels, data, label = 'Quantity', color = '#06b6d4') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const colors = ['#6366f1', '#06b6d4', '#22c55e', '#f59e0b', '#ef4444', '#a855f7', '#ec4899', '#14b8a6', '#f97316', '#84cc16'];

    return new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: label,
                data: data,
                backgroundColor: labels.map((_, i) => colors[i % colors.length] + '80'),
                borderColor: labels.map((_, i) => colors[i % colors.length]),
                borderWidth: 1,
                borderRadius: 6,
            }]
        },
        options: getChartOptions()
    });
}

function createDoughnutChart(canvasId, labels, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    return new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ['#6366f1', '#06b6d4'],
                borderColor: '#111827',
                borderWidth: 3,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', padding: 20, font: { family: 'Inter' } }
                }
            },
            cutout: '65%',
        }
    });
}

function getChartOptions() {
    return {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false,
            }
        },
        scales: {
            x: {
                grid: { color: 'rgba(255,255,255,0.05)' },
                ticks: { color: '#64748b', font: { family: 'Inter' } }
            },
            y: {
                grid: { color: 'rgba(255,255,255,0.05)' },
                ticks: { color: '#64748b', font: { family: 'Inter' } },
                beginAtZero: true,
            }
        }
    };
}
