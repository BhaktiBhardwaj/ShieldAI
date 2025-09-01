// Load CSV data
async function loadCSVData() {
    const authToken = localStorage.getItem('authToken');
    try {
        const response = await fetch('http://localhost:5000/api/threats', {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            }
        });
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(`Failed to fetch data: ${errorData.error || response.statusText}`);
        }
        return await response.json();
    } catch (error) {
        console.error('Error loading data:', error);
        alert(`Error loading data: ${error.message}`);
        return [];
    }
}

// Tab Switching Logic
const tabs = document.querySelectorAll('.tabs button');
const analysisTitle = document.querySelector('.analysis h2');
const analysisContainer = document.querySelector('.analysis');

async function updateAnalytics() {
    const csvData = await loadCSVData();

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            const tabName = tab.textContent.trim();

            // Change Analysis Title based on tab
            analysisTitle.textContent = tabName + " Analysis";

            if(tabName === "Platforms") {
                const platforms = {};
                csvData.forEach(row => {
                    if (!platforms[row.platform]) {
                        platforms[row.platform] = { total: 0, threats: 0 };
                    }
                    platforms[row.platform].total++;
                    if (row.label_propaganda === '1') {
                        platforms[row.platform].threats++;
                    }
                });

                const platformsHTML = Object.entries(platforms)
                    .sort((a, b) => b[1].threats - a[1].threats)
                    .map(([platform, data]) => {
                        const percentage = ((data.threats / data.total) * 100).toFixed(1);
                        return `
                            <div class="platform">
                                <div class="name">
                                    <div class="dot ${platform.toLowerCase()}"></div>
                                    <span>${platform}</span>
                                </div>
                                <div class="metrics">
                                    ${data.threats} threats 
                                    <span>${percentage}%</span>
                                </div>
                            </div>
                        `;
                    }).join('');

                analysisContainer.innerHTML = `<h2>Platform Analysis</h2>${platformsHTML}`;

            } else if(tabName === "Geographic") {
                const regions = {};
                csvData.forEach(row => {
                    if (!regions[row.region]) {
                        regions[row.region] = { total: 0, threats: 0 };
                    }
                    regions[row.region].total++;
                    if (row.label_propaganda === '1') {
                        regions[row.region].threats++;
                    }
                });

                const regionsHTML = Object.entries(regions)
                    .sort((a, b) => b[1].threats - a[1].threats)
                    .map(([region, data]) => {
                        const percentage = ((data.threats / data.total) * 100).toFixed(1);
                        const progressWidth = (data.threats / data.total) * 100;
                        return `
                            <div class="geo-item">
                                <span>${region}</span>
                                <div class="progress-bar">
                                    <div class="progress" style="width: ${progressWidth}%"></div>
                                </div>
                                <span>${data.threats} / ${data.total} (${percentage}%)</span>
                            </div>
                        `;
                    }).join('');

                analysisContainer.innerHTML = `<h2>Geographic Analysis</h2><div class="geo-section">${regionsHTML}</div>`;

            } else if(tabName === "Temporal") {
                const now = new Date();
                const last24h = new Date(now - 24 * 60 * 60 * 1000);
                const last7d = new Date(now - 7 * 24 * 60 * 60 * 1000);

                const temporal = {
                    '24h': { total: 0, threats: 0 },
                    '7d': { total: 0, threats: 0 }
                };

                csvData.forEach(row => {
                    const date = new Date(row.timestamp);
                    if (date >= last24h) {
                        temporal['24h'].total++;
                        if (row.label_propaganda === '1') temporal['24h'].threats++;
                    }
                    if (date >= last7d) {
                        temporal['7d'].total++;
                        if (row.label_propaganda === '1') temporal['7d'].threats++;
                    }
                });

                analysisContainer.innerHTML = `
                    <h2>Temporal Analysis</h2>
                    <div class="platform">
                        <div class="name">
                            <div class="dot"></div>
                            <span>Last 24 Hours</span>
                        </div>
                        <div class="metrics">
                            ${temporal['24h'].threats} threats / ${temporal['24h'].total} total
                            <span>${((temporal['24h'].threats / temporal['24h'].total) * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                    <div class="platform">
                        <div class="name">
                            <div class="dot"></div>
                            <span>Last 7 Days</span>
                        </div>
                        <div class="metrics">
                            ${temporal['7d'].threats} threats / ${temporal['7d'].total} total
                            <span>${((temporal['7d'].threats / temporal['7d'].total) * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                `;
            }
        });
    });
}

// Initialize analytics
document.addEventListener('DOMContentLoaded', () => {
    updateAnalytics();
});

// Filter dropdown change demo
const filterDropdowns = document.querySelectorAll('.filters select');
filterDropdowns.forEach(dropdown => {
  dropdown.addEventListener('change', () => {
    console.log('Filter changed:', dropdown.value);
    // You can add logic here to dynamically update stats or platforms
    // Example: Recalculate totals based on selected region or timeframe
  });
});

// Export button demo
document.querySelector('.filters button').addEventListener('click', () => {
  alert('Exporting analytics data... (Demo)');
});

// Header buttons demo
document.querySelectorAll('.header .actions button').forEach(btn => {
  btn.addEventListener('click', () => {
    alert(btn.textContent + ' clicked! (Demo)');
  });
});
