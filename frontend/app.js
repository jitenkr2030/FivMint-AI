/**
 * FivMint AI - Production Dashboard Application
 */

const API_BASE = 'http://localhost:8000';

// ================================
// Application State
// ================================

const state = {
    token: localStorage.getItem('fivmint_token'),
    user: null,
    currentPage: 'dashboard',
    predictions: [],
    apiKeys: [],
    webhooks: [],
    pagination: { page: 1, limit: 20 },
    subscription: null,
    plans: [],
    paymentMethods: [],
    billingInterval: 'monthly'
};

// ================================
// API Client
// ================================

const api = {
    async request(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (state.token) {
            headers['Authorization'] = `Bearer ${state.token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.detail || 'Request failed');
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },
    
    // Auth
    async login(email, password) {
        return this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
    },
    
    async register(data) {
        return this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    async getMe() {
        return this.request('/auth/me');
    },
    
    // API Keys
    async getApiKeys() {
        return this.request('/auth/api-keys');
    },
    
    async createApiKey(name) {
        return this.request('/auth/api-keys', {
            method: 'POST',
            body: JSON.stringify({ name })
        });
    },
    
    async revokeApiKey(keyId) {
        return this.request(`/auth/api-keys/${keyId}`, {
            method: 'DELETE'
        });
    },
    
    // Predictions
    async predict(data) {
        return this.request('/v1/predict', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    async getPredictions(domain = '', limit = 50, offset = 0) {
        let url = `/v1/predictions?limit=${limit}&offset=${offset}`;
        if (domain) url += `&domain=${domain}`;
        return this.request(url);
    },
    
    // Credits
    async getCredits() {
        return this.request('/v1/credits/balance');
    },
    
    async getPackages() {
        return this.request('/v1/credits/packages');
    },
    
    async purchaseCredits(packageId) {
        return this.request('/v1/credits/purchase', {
            method: 'POST',
            body: JSON.stringify({ package_id: packageId })
        });
    },
    
    async getTransactions() {
        return this.request('/v1/credits/transactions');
    },
    
    // Webhooks
    async getWebhooks() {
        return this.request('/v1/webhooks/');
    },
    
    async createWebhook(data) {
        return this.request('/v1/webhooks/', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    async deleteWebhook(webhookId) {
        return this.request(`/v1/webhooks/${webhookId}`, {
            method: 'DELETE'
        });
    },
    
    async testWebhook(webhookId) {
        return this.request(`/v1/webhooks/${webhookId}/test`, {
            method: 'POST'
        });
    },
    
    // Analytics
    async getUsageStats() {
        return this.request('/v1/analytics/usage');
    },
    
    async getAccuracy() {
        return this.request('/v1/analytics/accuracy');
    },
    
    async getAnalyticsSummary() {
        return this.request('/v1/analytics/summary');
    },
    
    // Billing & Subscriptions
    async getPlans() {
        return this.request('/v1/billing/plans');
    },
    
    async getCurrentSubscription() {
        return this.request('/v1/billing/subscriptions/current');
    },
    
    async createSubscription(planTier, paymentMethodId) {
        return this.request('/v1/billing/subscriptions', {
            method: 'POST',
            body: JSON.stringify({
                plan_tier: planTier,
                payment_method_id: paymentMethodId
            })
        });
    },
    
    async updateSubscription(planTier) {
        return this.request('/v1/billing/subscriptions', {
            method: 'PUT',
            body: JSON.stringify({ plan_tier: planTier })
        });
    },
    
    async cancelSubscription(immediately = false, reason = '') {
        return this.request('/v1/billing/subscriptions', {
            method: 'DELETE',
            body: JSON.stringify({
                immediately,
                cancellation_reason: reason
            })
        });
    },
    
    async getPaymentMethods() {
        return this.request('/v1/billing/payment-methods');
    },
    
    async addPaymentMethod(paymentMethodId) {
        return this.request('/v1/billing/payment-methods', {
            method: 'POST',
            body: JSON.stringify({ payment_method_id: paymentMethodId })
        });
    },
    
    async removePaymentMethod(paymentMethodId) {
        return this.request(`/v1/billing/payment-methods/${paymentMethodId}`, {
            method: 'DELETE'
        });
    },
    
    async getUsageRecords(startDate = null, endDate = null) {
        let url = '/v1/billing/usage';
        const params = [];
        if (startDate) params.push(`start_date=${startDate}`);
        if (endDate) params.push(`end_date=${endDate}`);
        if (params.length) url += '?' + params.join('&');
        return this.request(url);
    },
    
    async createCheckoutSession(planTier) {
        return this.request('/v1/billing/checkout-session', {
            method: 'POST',
            body: JSON.stringify({ plan_tier: planTier })
        });
    }
};

// ================================
// UI Functions
// ================================

function showAuthModal() {
    document.getElementById('authModal').classList.add('active');
}

function hideAuthModal() {
    document.getElementById('authModal').classList.remove('active');
}

function showError(message) {
    const errorEl = document.getElementById('authError');
    errorEl.textContent = message;
    errorEl.classList.add('active');
    setTimeout(() => errorEl.classList.remove('active'), 5000);
}

function updateUserDisplay() {
    if (state.user) {
        const initials = (state.user.full_name || state.user.email)
            .split(' ')
            .map(n => n[0])
            .join('')
            .toUpperCase()
            .slice(0, 2);
        
        document.getElementById('userAvatar').textContent = initials;
        document.getElementById('userName').textContent = state.user.full_name || state.user.email;
        document.getElementById('sidebarCredits').textContent = state.user.credits_balance.toLocaleString();
    }
}

function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = (now - date) / 1000;
    
    if (diff < 60) return `${Math.floor(diff)}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return date.toLocaleDateString();
}

function getProbabilityClass(prob) {
    if (prob >= 0.7) return 'high';
    if (prob >= 0.4) return 'medium';
    return 'low';
}

// ================================
// Page Rendering
// ================================

async function renderDashboard() {
    try {
        // Update stats
        document.getElementById('statCredits').textContent = state.user.credits_balance.toLocaleString();
        document.getElementById('statPredictions').textContent = state.user.total_credits_used.toLocaleString();
        
        // Get usage stats
        const usage = await api.getUsageStats();
        document.getElementById('statLatency').textContent = `${Math.round(usage.avg_latency_ms)}ms`;
        
        // Get accuracy
        const accuracy = await api.getAccuracy();
        let totalAccuracy = 0;
        let count = 0;
        
        const accuracyContainer = document.getElementById('domainAccuracy');
        accuracyContainer.innerHTML = '';
        
        const allDomains = [
            { id: 'security', name: 'Security' },
            { id: 'logistics', name: 'Logistics' },
            { id: 'finance', name: 'Finance' },
            { id: 'healthcare', name: 'Healthcare' },
            { id: 'energy', name: 'Energy' },
            { id: 'manufacturing', name: 'Manufacturing' },
            { id: 'retail', name: 'Retail' },
            { id: 'agriculture', name: 'Agriculture' },
            { id: 'hr', name: 'HR & Workforce' },
            { id: 'telecom', name: 'Telecom' },
            { id: 'sports', name: 'Sports' },
            { id: 'insurance', name: 'Insurance' },
            { id: 'automotive', name: 'Automotive' }
        ];
        
        for (const domain of allDomains) {
            const domainData = accuracy.find(a => a.domain === domain.id) || { accuracy: 0 };
            const pct = Math.round(domainData.accuracy * 100);
            totalAccuracy += pct;
            count++;
            
            accuracyContainer.innerHTML += `
                <div class="accuracy-item">
                    <span class="domain-name">${domain.name}</span>
                    <div class="accuracy-bar">
                        <div class="accuracy-fill ${domain.id}" style="width: ${pct}%"></div>
                    </div>
                    <span class="accuracy-value">${pct}%</span>
                </div>
            `;
        }
        
        document.getElementById('statAccuracy').textContent = count > 0 ? `${Math.round(totalAccuracy / count)}%` : '--';
        
        // Get recent predictions
        const predictions = await api.getPredictions('', 5, 0);
        renderPredictionsTable('recentPredictions', predictions, false);
        
    } catch (error) {
        console.error('Dashboard error:', error);
    }
}

function renderPredictionsTable(containerId, predictions, showAll = true) {
    const container = document.getElementById(containerId);
    
    if (!predictions || predictions.length === 0) {
        container.innerHTML = `
            <div class="table-header">
                <span>ID</span>
                <span>Domain</span>
                <span>Intent</span>
                <span>Probability</span>
                <span>Action</span>
                <span>Latency</span>
                <span>Time</span>
            </div>
            <div class="table-empty">No predictions yet</div>
        `;
        return;
    }
    
    const header = showAll 
        ? `<div class="table-header">
                <span>Prediction ID</span>
                <span>Domain</span>
                <span>Intent</span>
                <span>Probability</span>
                <span>Confidence</span>
                <span>Action</span>
                <span>Latency</span>
                <span>Time</span>
           </div>`
        : `<div class="table-header">
                <span>ID</span>
                <span>Domain</span>
                <span>Intent</span>
                <span>Probability</span>
                <span>Action</span>
                <span>Latency</span>
                <span>Time</span>
           </div>`;
    
    const rows = predictions.map(p => {
        const probClass = getProbabilityClass(p.probability);
        const prob = (p.probability * 100).toFixed(1);
        const conf = (p.confidence * 100).toFixed(0);
        
        if (showAll) {
            return `
                <div class="table-row">
                    <span class="pred-id">${p.prediction_id}</span>
                    <span class="pred-domain ${p.domain}">${p.domain}</span>
                    <span>${p.intent.replace(/_/g, ' ')}</span>
                    <span class="pred-prob ${probClass}">${prob}%</span>
                    <span>${conf}%</span>
                    <span>${p.recommended_action.replace(/-/g, ' ')}</span>
                    <span>${p.latency_ms}ms</span>
                    <span class="pred-time">${formatTime(p.timestamp_utc)}</span>
                </div>
            `;
        }
        return `
            <div class="table-row">
                <span class="pred-id">${p.prediction_id.slice(0, 12)}...</span>
                <span class="pred-domain ${p.domain}">${p.domain}</span>
                <span>${p.intent.replace(/_/g, ' ')}</span>
                <span class="pred-prob ${probClass}">${prob}%</span>
                <span>${p.recommended_action.replace(/-/g, ' ')}</span>
                <span>${p.latency_ms}ms</span>
                <span class="pred-time">${formatTime(p.timestamp_utc)}</span>
            </div>
        `;
    }).join('');
    
    container.innerHTML = header + rows;
}

async function renderPredictionsPage() {
    const domain = document.getElementById('filterDomain').value;
    const offset = (state.pagination.page - 1) * state.pagination.limit;
    
    try {
        const predictions = await api.getPredictions(domain, state.pagination.limit, offset);
        renderPredictionsTable('allPredictions', predictions, true);
        document.getElementById('currentPage').textContent = state.pagination.page;
    } catch (error) {
        console.error('Predictions error:', error);
    }
}

async function renderApiKeysPage() {
    try {
        const keys = await api.getApiKeys();
        const container = document.getElementById('apiKeysList');
        
        if (keys.length === 0) {
            container.innerHTML = '<div class="table-empty">No API keys yet. Create one to get started.</div>';
            return;
        }
        
        container.innerHTML = keys.map(key => `
            <div class="key-item">
                <div class="key-info">
                    <span class="key-name">${key.name}</span>
                    <span class="key-prefix">${key.key_prefix}</span>
                    <span class="key-meta">Created: ${formatTime(key.created_at)} | Last used: ${key.last_used_at ? formatTime(key.last_used_at) : 'Never'}</span>
                </div>
                <div class="key-actions">
                    <button class="btn btn-sm btn-danger" onclick="app.revokeApiKey(${key.id})">Revoke</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('API keys error:', error);
    }
}

async function renderWebhooksPage() {
    try {
        const webhooks = await api.getWebhooks();
        const container = document.getElementById('webhooksList');
        
        if (webhooks.length === 0) {
            container.innerHTML = '<div class="table-empty">No webhooks configured. Add one to receive alerts.</div>';
            return;
        }
        
        container.innerHTML = webhooks.map(wh => `
            <div class="webhook-item">
                <div class="webhook-info">
                    <span class="webhook-url">${wh.url}</span>
                    <span class="webhook-meta">
                        Domain: ${wh.domain || 'All'} | 
                        Threshold: ${(wh.probability_threshold * 100).toFixed(0)}% | 
                        Calls: ${wh.total_calls} (${wh.successful_calls} successful)
                    </span>
                </div>
                <div class="webhook-actions">
                    <button class="btn btn-sm btn-secondary" onclick="app.testWebhook(${wh.id})">Test</button>
                    <button class="btn btn-sm btn-danger" onclick="app.deleteWebhook(${wh.id})">Delete</button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Webhooks error:', error);
    }
}

async function renderBillingPage() {
    try {
        // Balance
        const credits = await api.getCredits();
        document.getElementById('balanceValue').textContent = credits.credits_balance.toLocaleString();
        
        // Usage
        const usage = await api.getUsageStats();
        document.getElementById('usedToday').textContent = usage.credits_used_today.toLocaleString();
        document.getElementById('usedMonth').textContent = usage.credits_used_this_month.toLocaleString();
        
        // Current Subscription
        await renderSubscriptionSection();
        
        // Packages
        const packages = await api.getPackages();
        const packagesGrid = document.getElementById('packagesGrid');
        packagesGrid.innerHTML = packages.map((pkg, i) => `
            <div class="package-card ${i === 1 ? 'featured' : ''}" onclick="app.purchasePackage('${pkg.id}')">
                <div class="package-name">${pkg.name}</div>
                <div class="package-price">$${pkg.price_usd}</div>
                <div class="package-credits">${pkg.credits.toLocaleString()} credits</div>
            </div>
        `).join('');
        
        // Payment Methods
        await renderPaymentMethods();
        
        // Transactions
        const transactions = await api.getTransactions();
        const transactionsList = document.getElementById('transactionsList');
        
        if (transactions.length === 0) {
            transactionsList.innerHTML = '<div class="table-empty">No transactions yet</div>';
        } else {
            transactionsList.innerHTML = transactions.map(t => `
                <div class="transaction-item">
                    <div class="transaction-info">
                        <span class="transaction-type">${t.transaction_type}</span>
                        <span class="transaction-desc">${t.description || ''}</span>
                    </div>
                    <span class="transaction-amount ${t.amount > 0 ? 'positive' : 'negative'}">
                        ${t.amount > 0 ? '+' : ''}${t.amount.toLocaleString()}
                    </span>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Billing error:', error);
    }
}

async function renderSubscriptionSection() {
    const container = document.getElementById('subscriptionSection');
    if (!container) return;
    
    try {
        const subscription = await api.getCurrentSubscription();
        state.subscription = subscription;
        
        if (subscription && subscription.status === 'active') {
            const endDate = new Date(subscription.current_period_end).toLocaleDateString();
            container.innerHTML = `
                <div class="subscription-card active">
                    <div class="subscription-header">
                        <h3>Current Plan: <span class="plan-name">${subscription.plan?.name || 'Pro'}</span></h3>
                        <span class="subscription-status active">Active</span>
                    </div>
                    <div class="subscription-details">
                        <div class="detail-row">
                            <span class="detail-label">Monthly Credits</span>
                            <span class="detail-value">${(subscription.plan?.credits_per_month || 0).toLocaleString()}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">Next Billing Date</span>
                            <span class="detail-value">${endDate}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">Price</span>
                            <span class="detail-value">$${subscription.plan?.price_monthly || 0}/mo</span>
                        </div>
                    </div>
                    <div class="subscription-actions">
                        <button class="btn btn-secondary" onclick="app.showPage('pricing')">Change Plan</button>
                        <button class="btn btn-danger-outline" onclick="app.cancelSubscription()">Cancel Subscription</button>
                    </div>
                </div>
            `;
        } else {
            container.innerHTML = `
                <div class="subscription-card inactive">
                    <div class="subscription-header">
                        <h3>No Active Subscription</h3>
                        <span class="subscription-status inactive">Free Tier</span>
                    </div>
                    <p class="subscription-message">Upgrade to a paid plan to unlock more credits, faster processing, and premium features.</p>
                    <div class="subscription-actions">
                        <button class="btn btn-primary" onclick="app.showPage('pricing')">View Plans</button>
                    </div>
                </div>
            `;
        }
    } catch (error) {
        container.innerHTML = `
            <div class="subscription-card inactive">
                <div class="subscription-header">
                    <h3>Free Tier</h3>
                    <span class="subscription-status inactive">Active</span>
                </div>
                <p class="subscription-message">You're on the free tier. Upgrade for more credits and features.</p>
                <div class="subscription-actions">
                    <button class="btn btn-primary" onclick="app.showPage('pricing')">View Plans</button>
                </div>
            </div>
        `;
    }
}

async function renderPaymentMethods() {
    const container = document.getElementById('paymentMethodsSection');
    if (!container) return;
    
    try {
        const methods = await api.getPaymentMethods();
        state.paymentMethods = methods;
        
        if (methods.length === 0) {
            container.innerHTML = `
                <div class="payment-methods-empty">
                    <p>No payment methods on file</p>
                    <button class="btn btn-secondary" onclick="app.addPaymentMethod()">Add Payment Method</button>
                </div>
            `;
        } else {
            container.innerHTML = `
                <div class="payment-methods-list">
                    ${methods.map(m => `
                        <div class="payment-method-item ${m.is_default ? 'default' : ''}">
                            <div class="payment-method-icon">
                                ${getCardIcon(m.card_brand)}
                            </div>
                            <div class="payment-method-info">
                                <span class="card-brand">${m.card_brand}</span>
                                <span class="card-last4">•••• ${m.card_last4}</span>
                                <span class="card-expiry">Expires ${m.card_exp_month}/${m.card_exp_year}</span>
                            </div>
                            ${m.is_default ? '<span class="default-badge">Default</span>' : ''}
                            <button class="btn btn-sm btn-danger-outline" onclick="app.removePaymentMethod('${m.stripe_payment_method_id}')">Remove</button>
                        </div>
                    `).join('')}
                </div>
                <button class="btn btn-secondary" onclick="app.addPaymentMethod()">Add Payment Method</button>
            `;
        }
    } catch (error) {
        console.error('Payment methods error:', error);
        container.innerHTML = `
            <div class="payment-methods-empty">
                <p>Unable to load payment methods</p>
                <button class="btn btn-secondary" onclick="app.addPaymentMethod()">Add Payment Method</button>
            </div>
        `;
    }
}

function getCardIcon(brand) {
    const icons = {
        visa: '<svg viewBox="0 0 24 24" width="32" height="20"><rect width="24" height="16" rx="2" fill="#1A1F71"/><path d="M9.5 12.5l.8-4h1.2l-.8 4h-1.2zm4.5 0l1.3-4h1.1l.4 2.6.9-2.6h1.1l-1.8 4h-1.1l-.5-2.8-.9 2.8h-1.1l-.4 0zm-6 0l-1.2-4h1.3l.7 2.8.3-2.8h1.2l-1.1 4h-1.2z" fill="white"/></svg>',
        mastercard: '<svg viewBox="0 0 24 24" width="32" height="20"><rect width="24" height="16" rx="2" fill="#EB001B"/><circle cx="9" cy="8" r="5" fill="#EB001B"/><circle cx="15" cy="8" r="5" fill="#F79E1B"/><path d="M12 4c1.2 1 2 2.4 2 4s-.8 3-2 4c-1.2-1-2-2.4-2-4s.8-3 2-4z" fill="#FF5F00"/></svg>',
        amex: '<svg viewBox="0 0 24 24" width="32" height="20"><rect width="24" height="16" rx="2" fill="#006FCF"/><text x="12" y="10" text-anchor="middle" fill="white" font-size="6" font-weight="bold">AMEX</text></svg>',
        default: '<svg viewBox="0 0 24 24" width="32" height="20"><rect width="24" height="16" rx="2" fill="#666"/><rect x="2" y="4" width="20" height="2" fill="#999"/><rect x="2" y="10" width="8" height="2" fill="#999"/></svg>'
    };
    return icons[brand?.toLowerCase()] || icons.default;
}

async function renderPricingPage() {
    const container = document.getElementById('pricingPlansContainer');
    if (!container) return;
    
    try {
        // Fetch plans from API or use static data
        const plans = [
            {
                tier: 'free',
                name: 'Free',
                price_monthly: 0,
                price_annual: 0,
                credits: 1000,
                features: [
                    '1,000 credits/month',
                    '10 requests/minute',
                    'Standard domains only',
                    'Community support',
                    '99% uptime SLA'
                ],
                cta: 'Current Plan',
                popular: false
            },
            {
                tier: 'starter',
                name: 'Starter',
                price_monthly: 49,
                price_annual: 39,
                credits: 25000,
                features: [
                    '25,000 credits/month',
                    '60 requests/minute',
                    'All 13 prediction domains',
                    'Email support',
                    '99.5% uptime SLA',
                    'Basic analytics'
                ],
                cta: 'Upgrade',
                popular: false
            },
            {
                tier: 'growth',
                name: 'Growth',
                price_monthly: 199,
                price_annual: 159,
                credits: 150000,
                features: [
                    '150,000 credits/month',
                    '300 requests/minute',
                    'All 13 prediction domains',
                    'Priority email support',
                    '99.9% uptime SLA',
                    'Advanced analytics',
                    'Webhook integrations',
                    'API key management'
                ],
                cta: 'Upgrade',
                popular: true
            },
            {
                tier: 'business',
                name: 'Business',
                price_monthly: 499,
                price_annual: 399,
                credits: 500000,
                features: [
                    '500,000 credits/month',
                    '1000 requests/minute',
                    'All 13 prediction domains',
                    'Dedicated support manager',
                    '99.95% uptime SLA',
                    'Custom analytics dashboard',
                    'Unlimited webhooks',
                    'SSO integration',
                    'Audit logs'
                ],
                cta: 'Upgrade',
                popular: false
            },
            {
                tier: 'enterprise',
                name: 'Enterprise',
                price_monthly: null,
                price_annual: null,
                credits: 'Unlimited',
                features: [
                    'Unlimited credits',
                    'Unlimited requests',
                    'Custom AI model training',
                    '24/7 phone & email support',
                    '99.99% uptime SLA',
                    'Dedicated infrastructure',
                    'Custom integrations',
                    'On-premise deployment',
                    'SLA guarantees',
                    'Custom contracts'
                ],
                cta: 'Contact Sales',
                popular: false
            }
        ];
        
        state.plans = plans;
        
        const isAnnual = state.billingInterval === 'annual';
        
        container.innerHTML = plans.map(plan => {
            const price = isAnnual ? plan.price_annual : plan.price_monthly;
            const isEnterprise = plan.tier === 'enterprise';
            const isCurrent = state.subscription?.plan?.tier === plan.tier || 
                             (!state.subscription && plan.tier === 'free');
            
            return `
                <div class="plan-card ${plan.popular ? 'popular' : ''} ${isCurrent ? 'current' : ''}">
                    ${plan.popular ? '<div class="popular-badge">Most Popular</div>' : ''}
                    <div class="plan-header">
                        <h3 class="plan-name">${plan.name}</h3>
                        <div class="plan-price">
                            ${isEnterprise 
                                ? '<span class="price-custom">Custom</span>' 
                                : `<span class="price-currency">$</span><span class="price-amount">${price}</span><span class="price-period">/${isAnnual ? 'mo' : 'mo'}</span>`
                            }
                        </div>
                        ${isAnnual && !isEnterprise && price > 0 
                            ? `<div class="price-savings">Save $${(plan.price_monthly - plan.price_annual) * 12}/year</div>` 
                            : ''}
                        <div class="plan-credits">
                            ${typeof plan.credits === 'number' 
                                ? `<strong>${plan.credits.toLocaleString()}</strong> credits/month`
                                : `<strong>${plan.credits}</strong> credits`
                            }
                        </div>
                    </div>
                    <ul class="plan-features">
                        ${plan.features.map(f => `<li><svg class="check-icon" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/></svg>${f}</li>`).join('')}
                    </ul>
                    <div class="plan-cta">
                        ${isCurrent 
                            ? '<button class="btn btn-current" disabled>Current Plan</button>'
                            : isEnterprise
                                ? '<button class="btn btn-enterprise" onclick="app.contactSales()">Contact Sales</button>'
                                : `<button class="btn btn-upgrade" onclick="app.selectPlan('${plan.tier}')">Upgrade to ${plan.name}</button>`
                        }
                    </div>
                </div>
            `;
        }).join('');
        
        // Setup billing toggle
        const toggleBtns = document.querySelectorAll('.billing-toggle .toggle-btn');
        toggleBtns.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.interval === state.billingInterval);
        });
        
    } catch (error) {
        console.error('Pricing page error:', error);
        container.innerHTML = '<div class="error-message">Failed to load pricing plans. Please try again.</div>';
    }
}

// ================================
// Application Object
// ================================

const app = {
    async init() {
        this.setupEventListeners();
        
        if (state.token) {
            try {
                state.user = await api.getMe();
                updateUserDisplay();
                hideAuthModal();
                this.showPage('dashboard');
            } catch (error) {
                localStorage.removeItem('fivmint_token');
                state.token = null;
                showAuthModal();
            }
        } else {
            showAuthModal();
        }
    },
    
    setupEventListeners() {
        // Auth tabs
        document.querySelectorAll('.auth-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.auth-form').forEach(f => f.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById(`${tab.dataset.tab}Form`).classList.add('active');
            });
        });
        
        // Login form
        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            try {
                const result = await api.login(
                    document.getElementById('loginEmail').value,
                    document.getElementById('loginPassword').value
                );
                state.token = result.access_token;
                state.user = result.user;
                localStorage.setItem('fivmint_token', state.token);
                updateUserDisplay();
                hideAuthModal();
                this.showPage('dashboard');
            } catch (error) {
                showError(error.message);
            }
        });
        
        // Register form
        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            try {
                const result = await api.register({
                    email: document.getElementById('registerEmail').value,
                    password: document.getElementById('registerPassword').value,
                    full_name: document.getElementById('registerName').value,
                    company: document.getElementById('registerCompany').value
                });
                state.token = result.access_token;
                state.user = result.user;
                localStorage.setItem('fivmint_token', state.token);
                updateUserDisplay();
                hideAuthModal();
                this.showPage('dashboard');
            } catch (error) {
                showError(error.message);
            }
        });
        
        // Navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                this.showPage(item.dataset.page);
            });
        });
        
        // Mobile menu
        document.getElementById('menuToggle').addEventListener('click', () => {
            document.getElementById('sidebar').classList.toggle('open');
        });
        
        // Playground
        document.getElementById('playgroundDomain').addEventListener('change', this.updateIntentOptions.bind(this));
        document.getElementById('runPrediction').addEventListener('click', this.runPrediction.bind(this));
        
        // API Keys
        document.getElementById('createApiKey').addEventListener('click', this.createApiKey.bind(this));
        document.getElementById('copyNewKey').addEventListener('click', this.copyNewKey.bind(this));
        
        // Webhooks
        document.getElementById('createWebhook').addEventListener('click', () => {
            document.getElementById('webhookModal').classList.add('active');
        });
        document.getElementById('webhookForm').addEventListener('submit', this.createWebhook.bind(this));
        
        // Predictions filter
        document.getElementById('filterDomain').addEventListener('change', renderPredictionsPage);
        document.getElementById('refreshPredictions').addEventListener('click', renderPredictionsPage);
        
        // Pagination
        document.getElementById('prevPage').addEventListener('click', () => {
            if (state.pagination.page > 1) {
                state.pagination.page--;
                renderPredictionsPage();
            }
        });
        document.getElementById('nextPage').addEventListener('click', () => {
            state.pagination.page++;
            renderPredictionsPage();
        });
    },
    
    showPage(page) {
        state.currentPage = page;
        
        // Update nav
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.toggle('active', item.dataset.page === page);
        });
        
        // Update page title
        const titles = {
            dashboard: 'Dashboard',
            playground: 'API Playground',
            predictions: 'Predictions',
            'api-keys': 'API Keys',
            webhooks: 'Webhooks',
            billing: 'Credits & Billing',
            pricing: 'Pricing Plans'
        };
        document.getElementById('pageTitle').textContent = titles[page] || page;
        
        // Show page
        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        document.getElementById(`page-${page}`).classList.add('active');
        
        // Render page content
        switch (page) {
            case 'dashboard':
                renderDashboard();
                break;
            case 'predictions':
                renderPredictionsPage();
                break;
            case 'api-keys':
                renderApiKeysPage();
                break;
            case 'webhooks':
                renderWebhooksPage();
                break;
            case 'billing':
                renderBillingPage();
                break;
            case 'pricing':
                renderPricingPage();
                break;
        }
        
        // Close mobile menu
        document.getElementById('sidebar').classList.remove('open');
    },
    
    updateIntentOptions() {
        const domain = document.getElementById('playgroundDomain').value;
        const intentSelect = document.getElementById('playgroundIntent');
        
        const intents = {
            security: [
                { value: 'incident_risk', label: 'Incident Risk' },
                { value: 'breach_probability', label: 'Breach Probability' },
                { value: 'anomaly_detection', label: 'Anomaly Detection' }
            ],
            logistics: [
                { value: 'eta_prediction', label: 'ETA Prediction' },
                { value: 'delay_risk', label: 'Delay Risk' },
                { value: 'route_optimization', label: 'Route Optimization' }
            ],
            finance: [
                { value: 'price_movement', label: 'Price Movement' },
                { value: 'volatility_forecast', label: 'Volatility Forecast' },
                { value: 'trend_prediction', label: 'Trend Prediction' }
            ],
            healthcare: [
                { value: 'patient_risk', label: 'Patient Risk' },
                { value: 'readmission_probability', label: 'Readmission Probability' },
                { value: 'disease_outbreak', label: 'Disease Outbreak' },
                { value: 'treatment_response', label: 'Treatment Response' }
            ],
            energy: [
                { value: 'demand_forecast', label: 'Demand Forecast' },
                { value: 'grid_failure_risk', label: 'Grid Failure Risk' },
                { value: 'renewable_output', label: 'Renewable Output' },
                { value: 'price_spike', label: 'Price Spike' }
            ],
            manufacturing: [
                { value: 'equipment_failure', label: 'Equipment Failure' },
                { value: 'quality_defect', label: 'Quality Defect' },
                { value: 'supply_disruption', label: 'Supply Disruption' },
                { value: 'yield_prediction', label: 'Yield Prediction' }
            ],
            retail: [
                { value: 'demand_prediction', label: 'Demand Prediction' },
                { value: 'churn_risk', label: 'Churn Risk' },
                { value: 'conversion_probability', label: 'Conversion Probability' },
                { value: 'stockout_risk', label: 'Stockout Risk' }
            ],
            agriculture: [
                { value: 'crop_yield', label: 'Crop Yield' },
                { value: 'pest_outbreak', label: 'Pest Outbreak' },
                { value: 'weather_impact', label: 'Weather Impact' },
                { value: 'soil_health', label: 'Soil Health' }
            ],
            hr: [
                { value: 'employee_churn', label: 'Employee Churn' },
                { value: 'hiring_success', label: 'Hiring Success' },
                { value: 'productivity_forecast', label: 'Productivity Forecast' },
                { value: 'burnout_risk', label: 'Burnout Risk' }
            ],
            telecom: [
                { value: 'network_failure', label: 'Network Failure' },
                { value: 'customer_churn', label: 'Customer Churn' },
                { value: 'capacity_overload', label: 'Capacity Overload' },
                { value: 'fraud_detection', label: 'Fraud Detection' }
            ],
            sports: [
                { value: 'match_outcome', label: 'Match Outcome' },
                { value: 'player_performance', label: 'Player Performance' },
                { value: 'injury_risk', label: 'Injury Risk' },
                { value: 'betting_odds', label: 'Betting Odds' }
            ],
            insurance: [
                { value: 'claim_probability', label: 'Claim Probability' },
                { value: 'fraud_risk', label: 'Fraud Risk' },
                { value: 'loss_prediction', label: 'Loss Prediction' },
                { value: 'policy_lapse', label: 'Policy Lapse' }
            ],
            automotive: [
                { value: 'accident_risk', label: 'Accident Risk' },
                { value: 'maintenance_due', label: 'Maintenance Due' },
                { value: 'traffic_prediction', label: 'Traffic Prediction' },
                { value: 'ev_range', label: 'EV Range' }
            ]
        };
        
        intentSelect.innerHTML = intents[domain].map(i => 
            `<option value="${i.value}">${i.label}</option>`
        ).join('');
        
        // Update sample payload
        const payloads = {
            security: {
                device_id: "gate-b-12",
                events: { motion_count_60s: 7, panic_pressed: false }
            },
            logistics: {
                vehicle_id: "TRK-4521",
                traffic_data: { density: 65, weather_impact: 0.2 }
            },
            finance: {
                symbol: "AAPL",
                indicators: { volatility_index: 42, momentum: 0.3 }
            },
            healthcare: {
                patient_id: "PT-12345",
                vitals: { vital_score: 45, infection_markers: 0.3 },
                patient: { age_factor: 0.6, comorbidity_index: 2 }
            },
            energy: {
                grid_id: "GRID-NE-001",
                grid: { current_load: 72, grid_stability: 0.92 },
                weather: { temperature: 28, humidity: 65 }
            },
            manufacturing: {
                machine_id: "CNC-M42",
                equipment: { age_years: 4, vibration_level: 45, runtime_hours: 3200 },
                production: { error_rate: 0.02, quality_score: 0.96 }
            },
            retail: {
                customer_id: "CUST-789",
                customer: { tenure_years: 2.5, purchase_frequency: 8, avg_order_value: 125 },
                behavior: { days_since_purchase: 15, cart_abandonment_rate: 0.4 }
            },
            agriculture: {
                field_id: "FIELD-A7",
                soil: { moisture: 55, ph: 6.5, fertilizer_level: 0.7 },
                weather: { temperature_avg: 24, rainfall_forecast: 12 },
                crop: { growth_stage: 0.6, pest_pressure: 0.2 }
            },
            hr: {
                employee_id: "EMP-4521",
                employee: { tenure_years: 3.5, performance_score: 4.2, salary_ratio: 0.95, engagement_score: 7.5 },
                work: { manager_rating: 4.1, team_size: 8, work_hours_avg: 45 }
            },
            telecom: {
                node_id: "NODE-NE-042",
                network: { equipment_age: 4.5, signal_quality: 0.85, bandwidth_usage: 72 },
                customer: { tenure_years: 2.5, monthly_spend: 89, support_tickets: 1 }
            },
            sports: {
                match_id: "MATCH-2024-115",
                team: { rating: 82, recent_form: 0.3, injuries_count: 1, player_fitness: 0.88 },
                match: { opponent_rating: 78, home_advantage: 1, head_to_head: 0.2 }
            },
            insurance: {
                policy_id: "POL-78923",
                policy: { age_years: 2.5, coverage_amount: 150000, deductible: 2000 },
                customer: { age: 42, risk_score: 45, claim_history: 1 }
            },
            automotive: {
                vehicle_id: "VIN-ABC123",
                vehicle: { age_years: 4, mileage: 45000, maintenance_score: 0.82, battery_health: 0.91 },
                driving: { driver_score: 0.88 },
                conditions: { road_conditions: 0.4, traffic_density: 55 }
            }
        };
        
        document.getElementById('playgroundPayload').value = JSON.stringify(payloads[domain], null, 2);
    },
    
    async runPrediction() {
        const btn = document.getElementById('runPrediction');
        const statusEl = document.getElementById('responseStatus');
        const responseEl = document.getElementById('playgroundResponse');
        
        btn.disabled = true;
        statusEl.textContent = 'Running...';
        statusEl.className = 'response-status';
        
        try {
            const payload = JSON.parse(document.getElementById('playgroundPayload').value);
            
            const result = await api.predict({
                domain: document.getElementById('playgroundDomain').value,
                intent: document.getElementById('playgroundIntent').value,
                window_minutes: parseInt(document.getElementById('playgroundWindow').value),
                payload
            });
            
            responseEl.textContent = JSON.stringify(result, null, 2);
            statusEl.textContent = `${result.latency_ms}ms`;
            statusEl.className = 'response-status success';
            
            // Animate gauge
            this.animateGauge(result.probability);
            document.getElementById('pgAction').textContent = result.recommended_action.replace(/-/g, ' ');
            
            // Update credits
            state.user.credits_balance -= result.credits_consumed;
            updateUserDisplay();
            
        } catch (error) {
            responseEl.textContent = JSON.stringify({ error: error.message }, null, 2);
            statusEl.textContent = 'Error';
            statusEl.className = 'response-status error';
        }
        
        btn.disabled = false;
    },
    
    animateGauge(probability) {
        const pct = probability * 100;
        document.getElementById('pgProbability').textContent = pct.toFixed(1);
        
        const arcLength = 251.2;
        const offset = arcLength - (probability * arcLength);
        document.getElementById('pgGaugeFill').style.strokeDashoffset = offset;
    },
    
    async createApiKey() {
        const name = prompt('Enter a name for this API key:', 'My API Key');
        if (!name) return;
        
        try {
            const result = await api.createApiKey(name);
            document.getElementById('newKeyValue').textContent = result.api_key;
            document.getElementById('newKeyModal').classList.add('active');
            renderApiKeysPage();
        } catch (error) {
            alert('Failed to create API key: ' + error.message);
        }
    },
    
    copyNewKey() {
        const key = document.getElementById('newKeyValue').textContent;
        navigator.clipboard.writeText(key);
        document.getElementById('copyNewKey').textContent = 'Copied!';
        setTimeout(() => {
            document.getElementById('copyNewKey').textContent = 'Copy';
        }, 2000);
    },
    
    async revokeApiKey(keyId) {
        if (!confirm('Are you sure you want to revoke this API key?')) return;
        
        try {
            await api.revokeApiKey(keyId);
            renderApiKeysPage();
        } catch (error) {
            alert('Failed to revoke API key: ' + error.message);
        }
    },
    
    async createWebhook(e) {
        e.preventDefault();
        
        try {
            await api.createWebhook({
                url: document.getElementById('webhookUrl').value,
                domain: document.getElementById('webhookDomain').value || null,
                probability_threshold: parseFloat(document.getElementById('webhookThreshold').value)
            });
            document.getElementById('webhookModal').classList.remove('active');
            document.getElementById('webhookForm').reset();
            renderWebhooksPage();
        } catch (error) {
            alert('Failed to create webhook: ' + error.message);
        }
    },
    
    async deleteWebhook(webhookId) {
        if (!confirm('Are you sure you want to delete this webhook?')) return;
        
        try {
            await api.deleteWebhook(webhookId);
            renderWebhooksPage();
        } catch (error) {
            alert('Failed to delete webhook: ' + error.message);
        }
    },
    
    async testWebhook(webhookId) {
        try {
            const result = await api.testWebhook(webhookId);
            alert(result.success ? `Webhook test successful! (${result.status_code})` : `Webhook test failed: ${result.error}`);
        } catch (error) {
            alert('Webhook test failed: ' + error.message);
        }
    },
    
    async purchasePackage(packageId) {
        if (!confirm(`Purchase ${packageId} package?`)) return;
        
        try {
            await api.purchaseCredits(packageId);
            state.user = await api.getMe();
            updateUserDisplay();
            renderBillingPage();
            alert('Credits purchased successfully!');
        } catch (error) {
            alert('Purchase failed: ' + error.message);
        }
    },
    
    // Subscription Management
    async selectPlan(planTier) {
        const plan = state.plans.find(p => p.tier === planTier);
        if (!plan) {
            alert('Invalid plan selected');
            return;
        }
        
        const isAnnual = state.billingInterval === 'annual';
        const price = isAnnual ? plan.price_annual : plan.price_monthly;
        
        // Check if user has payment methods
        if (state.paymentMethods.length === 0) {
            const proceed = confirm(`You'll need to add a payment method to subscribe to ${plan.name} ($${price}/mo). Would you like to proceed?`);
            if (proceed) {
                await this.addPaymentMethod();
                // After adding payment method, try to subscribe
                if (state.paymentMethods.length > 0) {
                    await this.createSubscription(planTier);
                }
            }
            return;
        }
        
        const confirmMsg = state.subscription?.status === 'active'
            ? `Upgrade to ${plan.name} ($${price}/mo)? Your subscription will be updated immediately.`
            : `Subscribe to ${plan.name} ($${price}/mo)?`;
        
        if (confirm(confirmMsg)) {
            await this.createSubscription(planTier);
        }
    },
    
    async createSubscription(planTier) {
        try {
            const defaultPayment = state.paymentMethods.find(p => p.is_default) || state.paymentMethods[0];
            
            if (state.subscription?.status === 'active') {
                // Upgrade/downgrade existing subscription
                await api.updateSubscription(planTier);
                alert('Subscription updated successfully!');
            } else {
                // New subscription
                await api.createSubscription(planTier, defaultPayment.stripe_payment_method_id);
                alert('Subscription created successfully!');
            }
            
            // Refresh user data
            state.user = await api.getMe();
            state.subscription = await api.getCurrentSubscription();
            updateUserDisplay();
            this.showPage('billing');
        } catch (error) {
            alert('Failed to create subscription: ' + error.message);
        }
    },
    
    async cancelSubscription() {
        const reason = prompt('Please tell us why you\'re canceling (optional):');
        
        const cancelImmediately = confirm('Do you want to cancel immediately? Click Cancel to keep your subscription until the end of the billing period.');
        
        try {
            await api.cancelSubscription(cancelImmediately, reason || '');
            
            if (cancelImmediately) {
                alert('Your subscription has been cancelled immediately.');
            } else {
                alert('Your subscription will be cancelled at the end of the current billing period.');
            }
            
            state.subscription = await api.getCurrentSubscription();
            state.user = await api.getMe();
            updateUserDisplay();
            renderBillingPage();
        } catch (error) {
            alert('Failed to cancel subscription: ' + error.message);
        }
    },
    
    async addPaymentMethod() {
        // In a real implementation, this would open Stripe Elements
        // For demo purposes, we'll simulate adding a card
        const cardNumber = prompt('Enter card number (demo - use 4242424242424242):');
        if (!cardNumber) return;
        
        try {
            // In production, you'd use Stripe.js to create a PaymentMethod
            // For demo, we'll just show a message
            alert('In production, this would open a secure payment form powered by Stripe.');
            
            // Simulate adding a payment method
            // await api.addPaymentMethod(stripePaymentMethodId);
            
            // Refresh payment methods
            await renderPaymentMethods();
        } catch (error) {
            alert('Failed to add payment method: ' + error.message);
        }
    },
    
    async removePaymentMethod(paymentMethodId) {
        if (!confirm('Remove this payment method?')) return;
        
        try {
            await api.removePaymentMethod(paymentMethodId);
            await renderPaymentMethods();
            alert('Payment method removed.');
        } catch (error) {
            alert('Failed to remove payment method: ' + error.message);
        }
    },
    
    toggleBillingInterval(interval) {
        state.billingInterval = interval;
        
        // Update toggle buttons
        document.querySelectorAll('.billing-toggle .toggle-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.interval === interval);
        });
        
        // Re-render pricing cards with new interval
        renderPricingPage();
    },
    
    contactSales() {
        const email = 'sales@fivmint.ai';
        const subject = 'Enterprise Plan Inquiry';
        const body = `Hi FivMint Team,\n\nI'm interested in learning more about the Enterprise plan for my organization.\n\nCompany: ${state.user?.company || '[Your Company]'}\nContact: ${state.user?.email || '[Your Email]'}\n\nPlease reach out to discuss our requirements.\n\nBest regards`;
        
        window.location.href = `mailto:${email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    }
};

// Initialize on load
document.addEventListener('DOMContentLoaded', () => app.init());
