// DBI - Danindia Business Intelligence - Main Application

const API_BASE_URL = 'http://localhost:8000';

class DBIApp {
    constructor() {
        this.token = localStorage.getItem('dbi_token');
        this.user = JSON.parse(localStorage.getItem('dbi_user') || 'null');
        this.init();
    }

    init() {
        // Check authentication status
        if (this.token) {
            this.setupAuthenticatedApp();
        } else {
            this.setupAuthPages();
        }
    }

    // Auth functions
    setupAuthPages() {
        const currentPath = window.location.pathname;
        if (!currentPath.includes('index.html') && currentPath !== '/') {
            window.location.href = 'index.html';
            return;
        }

        document.getElementById('loginForm')?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.login();
        });

        document.getElementById('registerForm')?.addEventListener('submit', (e) => {
            e.preventDefault();
            this.register();
        });

        // Toggle between login/register
        document.getElementById('showRegister')?.addEventListener('click', (e) => {
            e.preventDefault();
            document.getElementById('loginForm').style.display = 'none';
            document.getElementById('registerForm').style.display = 'block';
        });

        document.getElementById('showLogin')?.addEventListener('click', (e) => {
            e.preventDefault();
            document.getElementById('registerForm').style.display = 'none';
            document.getElementById('loginForm').style.display = 'block';
        });
    }

    async login() {
        const username = document.getElementById('loginUsername').value;
        const password = document.getElementById('loginPassword').value;

        try {
            const response = await fetch(`${API_BASE_URL}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            if (!response.ok) {
                throw new Error('Invalid credentials');
            }

            const data = await response.json();
            this.token = data.access_token;
            this.user = data.user;
            
            localStorage.setItem('dbi_token', this.token);
            localStorage.setItem('dbi_user', JSON.stringify(this.user));
            
            window.location.href = 'dashboard.html';
        } catch (error) {
            alert('Login failed: ' + error.message);
        }
    }

    async register() {
        const userData = {
            email: document.getElementById('regEmail').value,
            username: document.getElementById('regUsername').value,
            password: document.getElementById('regPassword').value,
            business_name: document.getElementById('regBusinessName').value,
            full_name: document.getElementById('regFullName').value
        };

        try {
            const response = await fetch(`${API_BASE_URL}/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(userData)
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Registration failed');
            }

            const data = await response.json();
            this.token = data.access_token;
            this.user = data.user;
            
            localStorage.setItem('dbi_token', this.token);
            localStorage.setItem('dbi_user', JSON.stringify(this.user));
            
            window.location.href = 'dashboard.html';
        } catch (error) {
            alert('Registration failed: ' + error.message);
        }
    }

    logout() {
        localStorage.removeItem('dbi_token');
        localStorage.removeItem('dbi_user');
        window.location.href = 'index.html';
    }

    // API Helper
    async apiCall(endpoint, method = 'GET', body = null) {
        const headers = {
            'Authorization': `Bearer ${this.token}`,
            'Content-Type': 'application/json'
        };

        const config = { method, headers };
        if (body) {
            config.body = JSON.stringify(body);
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
        
        if (response.status === 401) {
            this.logout();
            throw new Error('Session expired');
        }

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Request failed');
        }

        return response.json();
    }

    // Setup authenticated pages
    setupAuthenticatedApp() {
        const currentPath = window.location.pathname;
        
        // Update navigation
        document.querySelectorAll('.user-business-name').forEach(el => {
            el.textContent = this.user?.business_name || 'My Business';
        });

        // Setup logout buttons
        document.querySelectorAll('.btn-logout').forEach(btn => {
            btn.addEventListener('click', () => this.logout());
        });

        // Route to appropriate page setup
        if (currentPath.includes('dashboard.html')) {
            this.setupDashboard();
        } else if (currentPath.includes('inventory.html')) {
            this.setupInventory();
        } else if (currentPath.includes('sales.html')) {
            this.setupSales();
        } else if (currentPath.includes('expenses.html')) {
            this.setupExpenses();
        } else if (currentPath.includes('reports.html')) {
            this.setupReports();
        }
    }

    // Dashboard
    async setupDashboard() {
        try {
            const data = await this.apiCall('/dashboard');
            this.renderDashboard(data);
        } catch (error) {
            console.error('Dashboard error:', error);
        }
    }

    renderDashboard(data) {
        // Update stats
        document.getElementById('totalRevenue').textContent = `$${data.total_revenue.toLocaleString()}`;
        document.getElementById('totalExpenses').textContent = `$${data.total_expenses.toLocaleString()}`;
        
        const profitElement = document.getElementById('netProfit');
        profitElement.textContent = `$${Math.abs(data.net_profit).toLocaleString()}`;
        profitElement.className = `stat-value ${data.net_profit >= 0 ? 'profit' : 'loss'}`;
        
        document.getElementById('totalSales').textContent = data.total_sales_count;

        // Render low stock alerts
        const lowStockContainer = document.getElementById('lowStockAlerts');
        if (data.low_stock_products.length > 0) {
            lowStockContainer.innerHTML = data.low_stock_products.map(p => `
                <div class="alert alert-warning">
                    <strong>${p.name}</strong> - Stock: ${p.stock_quantity} (Threshold: ${p.low_stock_threshold})
                </div>
            `).join('');
        } else {
            lowStockContainer.innerHTML = '<p class="text-center">No low stock alerts</p>';
        }

        // Render top selling products
        const topProductsContainer = document.getElementById('topProducts');
        if (data.top_selling_products.length > 0) {
            topProductsContainer.innerHTML = data.top_selling_products.map((p, i) => `
                <div class="stat-card">
                    <div class="stat-label">#${i + 1} ${p.name}</div>
                    <div class="stat-value" style="font-size: 20px;">$${p.total_revenue.toLocaleString()}</div>
                    <div style="color: var(--gray);">${p.total_sold} units sold</div>
                </div>
            `).join('');
        }
    }

    // Inventory
    async setupInventory() {
        try {
            const products = await this.apiCall('/products/');
            const categories = await this.apiCall('/products/categories');
            this.renderInventory(products, categories);
        } catch (error) {
            console.error('Inventory error:', error);
        }
    }

    renderInventory(products, categories) {
        const container = document.getElementById('productsTable');
        container.innerHTML = products.map(p => `
            <tr>
                <td>${p.sku}</td>
                <td>${p.name}</td>
                <td>${p.category?.name || 'Uncategorized'}</td>
                <td>$${p.cost_price.toFixed(2)}</td>
                <td>$${p.selling_price.toFixed(2)}</td>
                <td>
                    <span class="badge ${p.stock_quantity <= p.low_stock_threshold ? 'badge-danger' : 'badge-success'}">
                        ${p.stock_quantity}
                    </span>
                </td>
                <td>
                    <button class="btn btn-sm btn-primary" onclick="editProduct(${p.id})">Edit</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteProduct(${p.id})">Delete</button>
                </td>
            </tr>
        `).join('');

        // Populate categories in form
        const categorySelect = document.getElementById('productCategory');
        if (categorySelect) {
            categorySelect.innerHTML = '<option value="">Select Category</option>' +
                categories.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        }

        // Setup add product form
        document.getElementById('addProductForm')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.addProduct();
        });
    }

    async addProduct() {
        const productData = {
            name: document.getElementById('productName').value,
            category_id: parseInt(document.getElementById('productCategory').value),
            cost_price: parseFloat(document.getElementById('costPrice').value),
            selling_price: parseFloat(document.getElementById('sellingPrice').value),
            stock_quantity: parseInt(document.getElementById('stockQuantity').value),
            low_stock_threshold: parseInt(document.getElementById('lowStockThreshold').value),
            description: document.getElementById('productDescription').value
        };

        try {
            await this.apiCall('/products/', 'POST', productData);
            alert('Product added successfully!');
            window.location.reload();
        } catch (error) {
            alert('Error adding product: ' + error.message);
        }
    }

    // Sales
    async setupSales() {
        try {
            const sales = await this.apiCall('/sales/');
            const products = await this.apiCall('/products/');
            this.renderSales(sales, products);
        } catch (error) {
            console.error('Sales error:', error);
        }
    }

    renderSales(sales, products) {
        const container = document.getElementById('salesTable');
        container.innerHTML = sales.map(s => `
            <tr>
                <td>${new Date(s.sale_date).toLocaleDateString()}</td>
                <td>${s.items.map(i => `${i.product_name} (${i.quantity})`).join(', ')}</td>
                <td>$${s.total_amount.toFixed(2)}</td>
                <td>${s.notes || '-'}</td>
            </tr>
        `).join('');

        // Populate products in sale form
        const productSelect = document.getElementById('saleProduct');
        if (productSelect) {
            productSelect.innerHTML = '<option value="">Select Product</option>' +
                products.map(p => `<option value="${p.id}">${p.name} (${p.stock_quantity} in stock)</option>`).join('');
        }

        // Setup add sale form
        document.getElementById('addSaleForm')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.addSale();
        });
    }

    async addSale() {
        const saleData = {
            items: [{
                product_id: parseInt(document.getElementById('saleProduct').value),
                quantity: parseInt(document.getElementById('saleQuantity').value)
            }],
            notes: document.getElementById('saleNotes').value
        };

        try {
            await this.apiCall('/sales/', 'POST', saleData);
            alert('Sale recorded successfully!');
            window.location.reload();
        } catch (error) {
            alert('Error recording sale: ' + error.message);
        }
    }

    // Expenses
    async setupExpenses() {
        try {
            const expenses = await this.apiCall('/expenses/');
            const categories = await this.apiCall('/expenses/categories');
            this.renderExpenses(expenses, categories);
        } catch (error) {
            console.error('Expenses error:', error);
        }
    }

    renderExpenses(expenses, categories) {
        const container = document.getElementById('expensesTable');
        container.innerHTML = expenses.map(e => `
            <tr>
                <td>${new Date(e.expense_date).toLocaleDateString()}</td>
                <td>${e.category?.name || 'Uncategorized'}</td>
                <td>$${e.amount.toFixed(2)}</td>
                <td>${e.description}</td>
            </tr>
        `).join('');

        // Populate categories in expense form
        const categorySelect = document.getElementById('expenseCategory');
        if (categorySelect) {
            categorySelect.innerHTML = '<option value="">Select Category</option>' +
                categories.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        }

        // Setup add expense form
        document.getElementById('addExpenseForm')?.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.addExpense();
        });
    }

    async addExpense() {
        const expenseData = {
            category_id: parseInt(document.getElementById('expenseCategory').value),
            amount: parseFloat(document.getElementById('expenseAmount').value),
            description: document.getElementById('expenseDescription').value
        };

        try {
            await this.apiCall('/expenses/', 'POST', expenseData);
            alert('Expense recorded successfully!');
            window.location.reload();
        } catch (error) {
            alert('Error recording expense: ' + error.message);
        }
    }

    // Reports
    async setupReports() {
        document.getElementById('generateReport')?.addEventListener('click', async () => {
            const period = document.getElementById('reportPeriod').value;
            try {
                const report = await this.apiCall(`/reports/?period=${period}`);
                this.renderReport(report);
            } catch (error) {
                alert('Error generating report: ' + error.message);
            }
        });
    }

    renderReport(report) {
        const container = document.getElementById('reportContent');
        container.innerHTML = `
            <div class="card">
                <div class="card-title">${report.period.toUpperCase()} REPORT</div>
                <p>${new Date(report.start_date).toLocaleDateString()} - ${new Date(report.end_date).toLocaleDateString()}</p>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">Revenue</div>
                    <div class="stat-value profit">$${report.revenue.toLocaleString()}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Expenses</div>
                    <div class="stat-value" style="color: var(--danger);">$${report.expenses.toLocaleString()}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Profit/Loss</div>
                    <div class="stat-value ${report.profit_loss >= 0 ? 'profit' : 'loss'}">
                        $${Math.abs(report.profit_loss).toLocaleString()}
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-title">Business Insights</div>
                ${report.business_insights.map(insight => `
                    <div class="alert alert-${insight.type === 'positive' ? 'success' : insight.type === 'warning' ? 'warning' : 'danger'}">
                        <strong>${insight.message}</strong><br>
                        ${insight.recommendation}
                    </div>
                `).join('')}
            </div>
        `;
    }
}

// Initialize app
const app = new DBIApp();

// Global functions for HTML onclick handlers
window.editProduct = async (id) => {
    alert('Edit functionality coming soon');
};

window.deleteProduct = async (id) => {
    if (confirm('Are you sure you want to delete this product?')) {
        try {
            await app.apiCall(`/products/${id}`, 'DELETE');
            alert('Product deleted successfully!');
            window.location.reload();
        } catch (error) {
            alert('Error deleting product: ' + error.message);
        }
    }
};