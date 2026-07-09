document.addEventListener('DOMContentLoaded', () => {
    const matchSelect = document.getElementById('match-select');
    const refreshBtn = document.getElementById('refresh-btn');
    const contentArea = document.getElementById('content-area');

    async function loadMatchList() {
        try {
            const response = await fetch('matches.json');
            const matches = await response.json();
            matches.forEach(match => {
                const option = document.createElement('option');
                option.value = `${match.home.toLowerCase()}-vs-${match.away.toLowerCase()}`;
                option.textContent = `${match.home} vs ${match.away} (${match.kickoff})`;
                matchSelect.appendChild(option);
            });
        } catch (error) {
            console.error('Cannot load match list:', error);
        }
    }

    async function loadMatchData(matchFolder) {
        try {
            const stages = ['12h', '3h', '15min'];
            let html = '';
            for (const stage of stages) {
                const url = `data/${matchFolder}-${stage}.json`;
                const resp = await fetch(url);
                if (resp.ok) {
                    const data = await resp.json();
                    html += `<div class="data-card">
                        <h3><i class="fas fa-clock"></i> Time: ${stage} before kickoff</h3>
                        <p><strong>AiScore:</strong> ${JSON.stringify(data.aiscore)}</p>
                        <p><strong>ESPN:</strong> ${JSON.stringify(data.espn)}</p>
                        <p><strong>Sky Sports:</strong> ${JSON.stringify(data.skysports)}</p>
                        <p><strong>MARCA:</strong> ${JSON.stringify(data.marca)}</p>
                    </div>`;
                }
            }
            if (html === '') {
                html = '<div class="placeholder"><i class="fas fa-exclamation-triangle"></i><p>No research data available for this match yet.</p></div>';
            }
            contentArea.innerHTML = html;
        } catch (error) {
            contentArea.innerHTML = '<div class="placeholder"><p>Error loading data.</p></div>';
        }
    }

    matchSelect.addEventListener('change', (e) => {
        const selected = e.target.value;
        if (selected) {
            loadMatchData(selected);
        } else {
            contentArea.innerHTML = '<div class="placeholder"><i class="fas fa-search"></i><p>Select a match to view research data</p></div>';
        }
    });

    refreshBtn.addEventListener('click', () => {
        const selected = matchSelect.value;
        if (selected) {
            loadMatchData(selected);
        }
    });

    loadMatchList();
});
