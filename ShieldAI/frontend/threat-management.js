document.addEventListener('DOMContentLoaded', async () => {
    // Check authentication
    const authToken = localStorage.getItem('authToken');
    if (!authToken) {
        window.location.href = 'login.html';
        return;
    }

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

    // Initialize threat management data
    async function updateThreatManagement() {
        const csvData = await loadCSVData();

        // Transform data to match expected format
        const threats = csvData.map((row, idx) => ({
            id: `THR-${row.id.slice(-3)}`, // Assuming 'id' is a string
            content: row.text,
            source: row.platform,
            location: row.region,
            category: row.category,
            risk_level: row.risk_keywords_count > 0 ? 'High' : 'Medium',
            status: idx < 10 ? 'Active' : 'Resolved',
            engagement: `${row.follower_count ? row.follower_count.toLocaleString() : 0} followers`,
            timestamp: row.timestamp
        }));

        const activeThreats = threats.filter(t => t.status === 'Active').length;
        const blockedThreats = threats.filter(t => t.status === 'Blocked').length;
        const resolvedThreats = threats.filter(t => t.status === 'Resolved').length;
        const investigating = threats.filter(t => t.risk_level === 'High' && t.status === 'Active').length;

        // Update statistics
        document.getElementById('active-threats').textContent = activeThreats;
        document.getElementById('investigating').textContent = investigating;
        document.getElementById('blocked-threats').textContent = blockedThreats;
        document.getElementById('resolved-threats').textContent = resolvedThreats;

        // Update threat list
        const threatListContainer = document.querySelector('.threat-list');
        threatListContainer.innerHTML = threats.slice(0, 10).map(threat => `
            <div class="threat-item">
                <span class="threat-id">${threat.id}</span>
                <span class="threat-content">${threat.content}</span>
                <span class="threat-source">${threat.source}</span>
                <span class="threat-location">${threat.location}</span>
                <span class="threat-category">${threat.category}</span>
                <span class="threat-risk">${threat.risk_level}</span>
                <span class="threat-status">${threat.status}</span>
                <span class="threat-engagement">${threat.engagement}</span>
                <span class="threat-timestamp">${threat.timestamp}</span>
            </div>
        `).join('');
    }

    // Initialize
    updateThreatManagement();
});
