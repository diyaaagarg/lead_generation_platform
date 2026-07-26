const API_BASE = "/api";
let categoryChartInstance = null;
let statusChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
    initTabs();
    loadDashboardStats();
    loadActivityLogs();
    loadLeads();
    loadCampaigns();
    loadSettings();

    // Form Event Listeners
    document.getElementById("quick-scrape-form")?.addEventListener("submit", handleQuickScrape);
    document.getElementById("full-scrape-form")?.addEventListener("submit", handleFullScrape);
    document.getElementById("settings-form")?.addEventListener("submit", handleSaveSettings);
});

// Toast Notifications
function showToast(message, type = "info") {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    const iconMap = {
        success: "fa-circle-check",
        error: "fa-circle-exclamation",
        info: "fa-circle-info"
    };

    toast.innerHTML = `<i class="fa-solid ${iconMap[type] || 'fa-bell'}"></i> <span>${message}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Navigation Tab Handler
function initTabs() {
    const navItems = document.querySelectorAll(".nav-item");
    navItems.forEach(item => {
        item.addEventListener("click", () => {
            const tabName = item.getAttribute("data-tab");
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    document.querySelectorAll(".nav-item").forEach(i => i.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(t => t.classList.remove("active"));

    const targetNav = document.querySelector(`.nav-item[data-tab="${tabName}"]`);
    const targetTab = document.getElementById(`tab-${tabName}`);

    if (targetNav) targetNav.classList.add("active");
    if (targetTab) targetTab.classList.add("active");

    const titleMap = {
        overview: "Overview & Analytics Dashboard",
        scraper: "1-Click Autopilot Pipeline",
        leads: "Business Directory & Lead Profiles",
        campaigns: "Outreach & AI Campaign Hub",
        settings: "SMTP Credentials & System Settings"
    };

    document.getElementById("page-title").textContent = titleMap[tabName] || "Dashboard";

    if (tabName === "overview") loadDashboardStats();
    if (tabName === "leads") loadLeads();
    if (tabName === "campaigns") loadCampaigns();
}

// Fetch & Display Dashboard Stats & Render Charts
async function loadDashboardStats() {
    try {
        const res = await fetch(`${API_BASE}/dashboard/stats`);
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById("stat-total-leads").textContent = data.total_leads || 0;
        document.getElementById("stat-scraped-leads").textContent = data.scraped_leads || 0;
        document.getElementById("stat-emails-generated").textContent = data.emails_generated || 0;
        document.getElementById("stat-emails-sent").textContent = data.emails_sent || 0;

        renderCharts(data);
    } catch (e) {
        console.error("Error loading stats:", e);
    }
}

function renderCharts(statsData) {
    // 1. Category Chart
    const ctxCat = document.getElementById("categoryChart")?.getContext("2d");
    if (ctxCat) {
        const catLabels = Object.keys(statsData.category_stats || {});
        const catValues = Object.values(statsData.category_stats || {});

        if (categoryChartInstance) categoryChartInstance.destroy();

        categoryChartInstance = new Chart(ctxCat, {
            type: "bar",
            data: {
                labels: catLabels.length ? catLabels : ["Restaurants", "Dental Clinics", "Software Co", "Legal"],
                datasets: [{
                    label: "Discovered Leads",
                    data: catValues.length ? catValues : [0, 0, 0, 0],
                    backgroundColor: "rgba(59, 130, 246, 0.6)",
                    borderColor: "#3b82f6",
                    borderWidth: 1,
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    x: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.05)" } },
                    y: { ticks: { color: "#94a3b8" }, grid: { color: "rgba(255,255,255,0.05)" } }
                }
            }
        });
    }

    // 2. Status Chart
    const ctxStatus = document.getElementById("statusChart")?.getContext("2d");
    if (ctxStatus) {
        if (statusChartInstance) statusChartInstance.destroy();

        statusChartInstance = new Chart(ctxStatus, {
            type: "doughnut",
            data: {
                labels: ["Pending Outreach", "Emails Sent", "Emails Failed"],
                datasets: [{
                    data: [
                        (statsData.total_leads || 0) - (statsData.emails_sent || 0) - (statsData.emails_failed || 0),
                        statsData.emails_sent || 0,
                        statsData.emails_failed || 0
                    ],
                    backgroundColor: ["#f59e0b", "#10b981", "#ef4444"],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: "#f8fafc" }, position: "bottom" }
                }
            }
        });
    }
}

// Fetch & Display Activity Stream
async function loadActivityLogs() {
    try {
        const res = await fetch(`${API_BASE}/dashboard/logs`);
        if (!res.ok) return;
        const logs = await res.json();

        const feed = document.getElementById("activity-feed");
        document.getElementById("activity-count").textContent = `${logs.length} Events`;

        if (!logs || logs.length === 0) {
            feed.innerHTML = `<div class="empty-state">No recent activity logs. Run a 1-Click Autopilot pipeline!</div>`;
            return;
        }

        feed.innerHTML = logs.map(l => {
            const dateStr = l.timestamp ? new Date(l.timestamp).toLocaleTimeString() : "";
            let typeClass = "scraped";
            if (l.event_type.includes("Website")) typeClass = "website";
            if (l.event_type.includes("Email")) typeClass = "email";
            if (l.event_type.includes("Error")) typeClass = "error";

            return `
                <div class="activity-item">
                    <span class="activity-type ${typeClass}">${l.event_type}</span>
                    <div class="activity-details">
                        <p><strong>${l.message}</strong></p>
                        ${l.details ? `<p style="font-size:11px; color:#94a3b8;">${l.details}</p>` : ''}
                        <span class="activity-time">${dateStr}</span>
                    </div>
                </div>
            `;
        }).join("");

    } catch (e) {
        console.error("Error loading logs:", e);
    }
}

// Quick Scrape / Fast Autopilot
async function handleQuickScrape(e) {
    e.preventDefault();
    const query = document.getElementById("quick-query").value;
    const limit = parseInt(document.getElementById("quick-limit").value);

    switchTab("scraper");
    document.getElementById("full-query").value = query;
    document.getElementById("full-limit").value = limit;

    startAutopilotPipeline(query, limit, true, true);
}

// Full Scrape Form
async function handleFullScrape(e) {
    e.preventDefault();
    const query = document.getElementById("full-query").value;
    const limit = parseInt(document.getElementById("full-limit").value);
    const autoAi = document.getElementById("auto-ai-check")?.checked ?? true;
    const autoSend = document.getElementById("auto-send-check")?.checked ?? true;

    startAutopilotPipeline(query, limit, autoAi, autoSend);
}

// 1-CLICK AUTOPILOT PIPELINE FUNCTION
async function startAutopilotPipeline(query, limit, autoAi, autoSend) {
    const btn = document.getElementById("full-scrape-btn");
    const progressBox = document.getElementById("scrape-progress-box");
    const resultsContainer = document.getElementById("scrape-results-container");

    btn.disabled = true;
    progressBox.classList.remove("hidden");
    resultsContainer.innerHTML = "";

    showToast(`🚀 Autopilot Started for query: "${query}"`, "info");

    try {
        const res = await fetch(`${API_BASE}/scraper/autopilot`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                query: query,
                limit: limit,
                auto_generate_ai: autoAi,
                auto_send_email: autoSend
            })
        });

        const data = await res.json();
        progressBox.classList.add("hidden");
        btn.disabled = false;

        if (!res.ok) {
            resultsContainer.innerHTML = `<div class="alert alert-danger">Error: ${data.detail || 'Autopilot pipeline failed'}</div>`;
            showToast(`Autopilot error: ${data.detail}`, "error");
            return;
        }

        resultsContainer.innerHTML = `
            <div class="alert alert-success margin-bottom-md" style="padding:16px; background:rgba(16,185,129,0.1); border:1px solid #10b981; border-radius:10px;">
                <h4 style="font-size:16px; font-weight:700; color:#10b981;"><i class="fa-solid fa-circle-check"></i> ${data.message}</h4>
                <div style="font-size:13px; margin-top:8px; display:flex; gap:16px; color:#e2e8f0;">
                    <span><strong>Discovered Leads:</strong> ${data.leads_discovered}</span>
                    <span><strong>AI Emails Drafted:</strong> ${data.emails_generated}</span>
                    <span><strong>Outreach Sent:</strong> ${data.emails_sent}</span>
                </div>
            </div>
        `;

        showToast(`🏁 Autopilot Complete! Found ${data.leads_discovered} leads & sent ${data.emails_sent} emails.`, "success");
        loadLeads();
        loadCampaigns();
        loadDashboardStats();
        loadActivityLogs();

    } catch (e) {
        btn.disabled = false;
        progressBox.classList.add("hidden");
        resultsContainer.innerHTML = `<div class="alert alert-danger">Network Error: ${e.message}</div>`;
        showToast(`Network Error: ${e.message}`, "error");
    }
}

// Load Leads Directory
async function loadLeads() {
    try {
        const res = await fetch(`${API_BASE}/businesses/`);
        if (!res.ok) return;
        const leads = await res.json();

        window.cachedLeads = leads;
        renderLeadsTable(leads);
    } catch (e) {
        console.error("Error loading leads:", e);
    }
}

function renderLeadsTable(leads) {
    const tbody = document.getElementById("leads-table-body");

    if (!leads || leads.length === 0) {
        tbody.innerHTML = `<tr><td colspan="7" class="text-center">No business leads found. Run 1-Click Autopilot above for "Restaurants in Bangalore"!</td></tr>`;
        return;
    }

    tbody.innerHTML = leads.map(l => {
        const badgeClass = l.email_status === "Sent" ? "sent" : (l.email_status === "Failed" ? "failed" : "pending");

        return `
            <tr>
                <td>
                    <strong style="cursor:pointer; color:#3b82f6;" onclick="openLeadDetailModal(${l.id})">${l.name}</strong><br>
                    <small style="color:#64748b;">${l.address || 'No address provided'}</small>
                </td>
                <td><span class="badge" style="background:rgba(255,255,255,0.05);">${l.category || 'Local'}</span></td>
                <td>
                    ${l.email ? `<i class="fa-solid fa-envelope" style="color:#10b981;"></i> ${l.email}` : '<span style="color:#64748b;">No Email</span>'}<br>
                    ${l.phone ? `<small style="color:#94a3b8;"><i class="fa-solid fa-phone"></i> ${l.phone}</small>` : ''}
                </td>
                <td>${l.rating ? `⭐ ${l.rating} (${l.reviews || 0})` : 'N/A'}</td>
                <td>
                    ${l.website ? `<a href="${l.website}" target="_blank" style="color:#3b82f6;"><i class="fa-solid fa-globe"></i> Website</a>` : ''}
                    ${l.linkedin ? ` <a href="${l.linkedin}" target="_blank" style="color:#0077b5;"><i class="fa-brands fa-linkedin"></i></a>` : ''}
                    ${l.facebook ? ` <a href="${l.facebook}" target="_blank" style="color:#1877f2;"><i class="fa-brands fa-facebook"></i></a>` : ''}
                </td>
                <td><span class="badge ${badgeClass}">${l.email_status || 'Pending'}</span></td>
                <td>
                    <button class="btn btn-sm btn-secondary" onclick="openEmailModal(${l.id})">
                        <i class="fa-solid fa-wand-magic-sparkles"></i> AI Email
                    </button>
                    ${l.email ? `
                        <button class="btn btn-sm btn-success" onclick="sendSingleEmail(${l.id})">
                            <i class="fa-solid fa-paper-plane"></i>
                        </button>
                    ` : ''}
                </td>
            </tr>
        `;
    }).join("");
}

function filterLeads() {
    const search = document.getElementById("lead-search-input").value.toLowerCase();
    const status = document.getElementById("lead-status-filter").value;

    if (!window.cachedLeads) return;

    const filtered = window.cachedLeads.filter(l => {
        const matchesSearch = !search || l.name.toLowerCase().includes(search) || (l.email && l.email.toLowerCase().includes(search)) || (l.category && l.category.toLowerCase().includes(search));
        const matchesStatus = !status || l.email_status === status;
        return matchesSearch && matchesStatus;
    });

    renderLeadsTable(filtered);
}

// Open Lead Detail Inspector Modal
function openLeadDetailModal(businessId) {
    const lead = window.cachedLeads.find(l => l.id === businessId);
    if (!lead) return;

    document.getElementById("detail-modal-title").textContent = lead.name;
    const content = document.getElementById("detail-modal-content");

    content.innerHTML = `
        <div style="font-size:13px; display:flex; flex-direction:column; gap:12px;">
            <div><strong>Category:</strong> ${lead.category || 'N/A'}</div>
            <div><strong>Address:</strong> ${lead.address || 'N/A'}</div>
            <div><strong>Phone:</strong> ${lead.phone || 'N/A'}</div>
            <div><strong>Email:</strong> ${lead.email || 'N/A'}</div>
            <div><strong>Rating:</strong> ⭐ ${lead.rating || 'N/A'} (${lead.reviews || 0} reviews)</div>
            <div><strong>Website:</strong> <a href="${lead.website}" target="_blank" style="color:#3b82f6;">${lead.website || 'N/A'}</a></div>
            <div><strong>Tech Stack:</strong> ${lead.tech_stack || 'Standard Web'}</div>
            <div style="padding:10px; background:rgba(0,0,0,0.2); border-radius:8px; border:1px solid #222e4a;">
                <strong>Website AI Overview:</strong>
                <p style="margin-top:6px; color:#94a3b8;">${lead.website_summary || 'No summary extracted yet.'}</p>
            </div>
            ${lead.ai_email ? `
                <div style="padding:10px; background:rgba(16,185,129,0.05); border-radius:8px; border:1px solid rgba(16,185,129,0.2);">
                    <strong>Generated Cold Outreach Email:</strong>
                    <pre style="margin-top:6px; white-space:pre-wrap; font-family:sans-serif; color:#e2e8f0;">${lead.ai_email}</pre>
                </div>
            ` : ''}
        </div>
    `;

    document.getElementById("lead-detail-modal").classList.remove("hidden");
}

function closeLeadDetailModal() {
    document.getElementById("lead-detail-modal").classList.add("hidden");
}

// AI Email Modal Logic
function openEmailModal(businessId) {
    const lead = window.cachedLeads.find(l => l.id === businessId);
    if (!lead) return;

    document.getElementById("modal-business-id").value = lead.id;
    document.getElementById("modal-business-name").textContent = `AI Cold Email Draft - ${lead.name}`;
    document.getElementById("modal-recipient-email").value = lead.email || "";
    document.getElementById("modal-email-body").value = lead.ai_email || "Click 'Regenerate AI Copy' to draft personalized cold outreach with Gemini 2.5 Flash...";

    document.getElementById("email-modal").classList.remove("hidden");
}

function closeEmailModal() {
    document.getElementById("email-modal").classList.add("hidden");
}

async function generateAIEmailForModal() {
    const businessId = document.getElementById("modal-business-id").value;
    const bodyArea = document.getElementById("modal-email-body");

    bodyArea.value = "Drafting personalized sales outreach email with Gemini 2.5 Flash...";
    showToast("Generating AI email with Gemini...", "info");

    try {
        const res = await fetch(`${API_BASE}/emails/generate/${businessId}`, { method: "POST" });
        const data = await res.json();

        if (res.ok) {
            bodyArea.value = data.ai_email;
            showToast("AI Email generated successfully!", "success");
            loadLeads();
        } else {
            bodyArea.value = `Error generating email: ${data.detail}`;
            showToast(`Error: ${data.detail}`, "error");
        }
    } catch (e) {
        bodyArea.value = `Network error: ${e.message}`;
    }
}

async function sendModalEmail() {
    const businessId = document.getElementById("modal-business-id").value;
    await sendSingleEmail(businessId);
    closeEmailModal();
}

async function sendSingleEmail(businessId) {
    showToast("Dispatching email via SMTP...", "info");
    try {
        const res = await fetch(`${API_BASE}/campaigns/send-single/${businessId}`, { method: "POST" });
        const data = await res.json();

        if (res.ok) {
            showToast(`Success: ${data.message}`, "success");
            loadLeads();
            loadDashboardStats();
            loadActivityLogs();
        } else {
            showToast(`Failed: ${data.detail}`, "error");
        }
    } catch (e) {
        showToast(`Network Error: ${e.message}`, "error");
    }
}

async function sendBatchEmails() {
    if (!window.cachedLeads) return;
    const pendingLeads = window.cachedLeads.filter(l => l.email && l.email_status !== "Sent");

    if (pendingLeads.length === 0) {
        showToast("No pending leads with valid emails found!", "info");
        return;
    }

    if (!confirm(`Dispatch AI Outreach to ${pendingLeads.length} pending leads?`)) return;

    showToast(`Sending batch to ${pendingLeads.length} leads...`, "info");
    try {
        const res = await fetch(`${API_BASE}/campaigns/send-batch`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ business_ids: pendingLeads.map(l => l.id) })
        });
        const data = await res.json();

        showToast(data.message, "success");
        loadLeads();
        loadCampaigns();
        loadDashboardStats();
        loadActivityLogs();
    } catch (e) {
        showToast(`Error sending batch: ${e.message}`, "error");
    }
}

// Seed Demo Leads
async function seedDemoLeads() {
    showToast("Seeding realistic B2B sample leads...", "info");

    const sampleLeads = [
        {
            name: "Apex Cloud Solutions",
            category: "Software Company",
            website: "https://apexcloud.io",
            phone: "+1 (415) 890-1234",
            email: "contact@apexcloud.io",
            address: "100 Market St, San Francisco, CA",
            rating: 4.9,
            reviews: 128,
            website_summary: "Apex Cloud provides enterprise cloud deployment, Kubernetes management, and microservice infrastructure.",
            services: "Cloud Consulting, DevOps, Microservices",
            tech_stack: "React / Next.js, Kubernetes, AWS",
            usp: "99.99% SLA Uptime & 24/7 Managed Support",
            linkedin: "https://linkedin.com/company/apexcloud",
            ai_email: "Subject: Cloud Infrastructure Optimization for Apex Cloud Solutions\n\nHi Apex Cloud Team,\n\nWe love your enterprise cloud work. We build custom AI automation and internal developer portals that accelerate microservice deployment.\n\nWould you be open for a quick 10-minute chat this week?\n\nBest regards,\nLeadFlow AI Team"
        },
        {
            name: "Mavalli Tiffin Room (MTR)",
            category: "Restaurant",
            website: "https://mavallitiffinroom.com",
            phone: "+91 80 2222 0022",
            email: "contact@mavallitiffinroom.com",
            address: "Lalbagh Fort Rd, Bangalore, India",
            rating: 4.6,
            reviews: 2150,
            website_summary: "MTR is a historic South Indian dining brand known for Rava Idli, Dosa, and authentic filter coffee.",
            services: "Dine-in, South Indian Cuisine, Catering",
            tech_stack: "WordPress, PHP",
            usp: "Legendary South Indian heritage dining since 1924",
            facebook: "https://facebook.com/mtrbangalore",
            ai_email: "Subject: AI Table Reservation & Online Ordering for Mavalli Tiffin Room\n\nHi MTR Team,\n\nWe love your iconic South Indian dining in Bangalore. We build AI-powered table reservation systems and automated WhatsApp customer engagement for restaurants.\n\nWould you be open for a quick 10-minute discovery call this week?\n\nBest regards,\nOutreach Team"
        },
        {
            name: "Toit Brewpub",
            category: "Restaurant & Brewery",
            website: "https://toit.in",
            phone: "+91 90197 13388",
            email: "info@toit.in",
            address: "Indiranagar, Bangalore, India",
            rating: 4.7,
            reviews: 1890,
            website_summary: "Toit is a popular craft brewery and pub in Bangalore serving artisanal beers, wood-fired pizzas, and global cuisine.",
            services: "Craft Beer, Dining, Events",
            tech_stack: "Custom HTML/JS, Node.js",
            usp: "Bangalore's pioneer craft brewery experience",
            instagram: "https://instagram.com/toitbangalore",
            ai_email: "Subject: Digital Customer Engagement & Event Automation for Toit\n\nHi Toit Bangalore Team,\n\nYour craft brewery in Indiranagar is legendary. We help top craft breweries automate event ticketing, VIP table bookings, and customer loyalty with AI tools.\n\nAre you available for a brief call this week?\n\nBest regards,\nLeadFlow AI Team"
        }
    ];

    for (const lead of sampleLeads) {
        try {
            await fetch(`${API_BASE}/businesses/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(lead)
            });
        } catch (e) {
            console.error("Error creating demo lead:", e);
        }
    }

    showToast("Demo leads successfully loaded!", "success");
    loadLeads();
    loadDashboardStats();
    loadActivityLogs();
}

// Load Campaigns Log
async function loadCampaigns() {
    try {
        const res = await fetch(`${API_BASE}/campaigns/`);
        if (!res.ok) return;
        const campaigns = await res.json();

        const tbody = document.getElementById("campaigns-table-body");
        if (!campaigns || campaigns.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="text-center">No campaign history recorded.</td></tr>`;
            return;
        }

        tbody.innerHTML = campaigns.map(c => `
            <tr>
                <td>#CMP-${c.id}</td>
                <td>Business #${c.business_id}</td>
                <td>${c.subject || 'Cold Outreach'}</td>
                <td><span class="badge ${c.status === 'Sent' ? 'sent' : 'failed'}">${c.status}</span></td>
                <td>${c.sent_at ? new Date(c.sent_at).toLocaleString() : 'N/A'}</td>
            </tr>
        `).join("");
    } catch (e) {
        console.error("Error loading campaigns:", e);
    }
}

// Settings Form
async function loadSettings() {
    try {
        const res = await fetch(`${API_BASE}/settings/`);
        if (!res.ok) return;
        const s = await res.json();

        if (s.smtp_server) document.getElementById("smtp_server").value = s.smtp_server;
        if (s.smtp_port) document.getElementById("smtp_port").value = s.smtp_port;
        if (s.smtp_username) document.getElementById("smtp_username").value = s.smtp_username;
        if (s.smtp_password) document.getElementById("smtp_password").value = s.smtp_password;
        if (s.sender_name) document.getElementById("sender_name").value = s.sender_name;
        if (s.daily_email_limit) document.getElementById("daily_email_limit").value = s.daily_email_limit;
        if (s.email_signature) document.getElementById("email_signature").value = s.email_signature;
    } catch (e) {
        console.error("Error loading settings:", e);
    }
}

async function handleSaveSettings(e) {
    e.preventDefault();
    const payload = {
        smtp_server: document.getElementById("smtp_server").value,
        smtp_port: parseInt(document.getElementById("smtp_port").value),
        smtp_username: document.getElementById("smtp_username").value,
        smtp_password: document.getElementById("smtp_password").value,
        sender_name: document.getElementById("sender_name").value,
        daily_email_limit: parseInt(document.getElementById("daily_email_limit").value),
        email_signature: document.getElementById("email_signature").value
    };

    try {
        const res = await fetch(`${API_BASE}/settings/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (res.ok) {
            showToast("SMTP settings saved successfully!", "success");
        } else {
            showToast("Failed to save settings.", "error");
        }
    } catch (e) {
        showToast(`Error: ${e.message}`, "error");
    }
}
