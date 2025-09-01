document.addEventListener("DOMContentLoaded", async () => {
    // Check authentication
    const authToken = localStorage.getItem('authToken');
    if (!authToken) {
        window.location.href = 'login.html';
        return;
    }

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

    // Process and update dashboard with API data
    async function updateDashboard() {
        const csvData = await loadCSVData();
        
        // Calculate statistics
        const stats = {
            total: csvData.length,
            propaganda: csvData.filter(row => row.label_propaganda === '1').length,
            highRisk: csvData.filter(row => row.risk_keywords_count > '2').length,
            botAccounts: csvData.filter(row => row.is_bot_like === '1').length
        };

        // Update counters
        document.getElementById('total-posts').textContent = stats.total;
        document.getElementById('propaganda-count').textContent = stats.propaganda;
        document.getElementById('high-risk-count').textContent = stats.highRisk;
        document.getElementById('bot-count').textContent = stats.botAccounts;

        // Update threat categories
        const categories = {};
        csvData.forEach(row => {
            if (!categories[row.category]) {
                categories[row.category] = 0;
            }
            categories[row.category]++;
        });

        const categoryContainer = document.querySelector('.category-breakdown');
        categoryContainer.innerHTML = Object.entries(categories).map(([category, count]) => `
            <div class="category">
                <span>${category}</span>
                <span>${count}</span>
            </div>
        `).join('');

        // Update trending hashtags
        const hashtags = {};
        csvData.forEach(row => {
            if (row.hashtag && !hashtags[row.hashtag]) {
                hashtags[row.hashtag] = 0;
            }
            if (row.hashtag) hashtags[row.hashtag]++;
        });

        // Sort and display top hashtags
        const topHashtags = Object.entries(hashtags)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 5);

        const trendingContainer = document.querySelector('.trending-hashtags');
        trendingContainer.innerHTML = topHashtags.map(([tag, count]) => `
            <div class="trend">
                <span>${tag}</span>
                <span>${count}</span>
            </div>
        `).join('');

        // Animate progress bars
        document.querySelectorAll(".fill").forEach(bar => {
            const finalWidth = bar.style.width;
            bar.style.width = '0';
            setTimeout(() => {
                bar.style.width = finalWidth;
            }, 100);
        });
    }

    // Initial update
    updateDashboard();

    // Fix navbar functionality
    const navLinks = document.querySelectorAll('nav ul li a');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            const href = link.getAttribute('href');
            if (href && href !== '#') {
                window.location.href = href;
            }
        });
    });
});
