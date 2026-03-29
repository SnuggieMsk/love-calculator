function renderReport(data) {
    if (!data) return;

    // Hero section
    document.getElementById('report-boy-name').textContent =
        document.getElementById('boy-name').value || 'Him';
    document.getElementById('report-girl-name').textContent =
        document.getElementById('girl-name').value || 'Her';

    // Animate score
    animateScore(data.overall_score || 0);

    // Fun summary
    document.getElementById('fun-summary').textContent = data.fun_summary || '';

    // Radar chart
    renderRadarChart(data.category_scores || {});

    // Category scores
    renderCategoryScores(data.category_scores || {});

    // Lists
    renderList('strengths-list', data.strengths || [], 'strength');
    renderList('challenges-list', data.challenges || [], 'challenge');
    renderList('advice-list', data.advice || [], 'advice');

    // Risk factors
    renderRisks(data.risk_factors || []);

    // Agent perspectives
    renderAgentPerspectives(data.detailed_perspectives || []);

    // Observer insights
    renderObserverInsights(data.observer_insights || []);
}

function animateScore(target) {
    const el = document.getElementById('score-value');
    let current = 0;
    const step = Math.max(1, Math.floor(target / 60));
    const interval = setInterval(() => {
        current += step;
        if (current >= target) {
            current = target;
            clearInterval(interval);
        }
        el.textContent = current;
    }, 25);
}

function renderRadarChart(scores) {
    const canvas = document.getElementById('radar-chart');
    if (!canvas || Object.keys(scores).length === 0) return;

    // Destroy existing chart
    if (window._radarChart) window._radarChart.destroy();

    const labels = Object.keys(scores).map(k => k.charAt(0).toUpperCase() + k.slice(1).replace(/_/g, ' '));
    const values = Object.values(scores);

    window._radarChart = new Chart(canvas, {
        type: 'radar',
        data: {
            labels,
            datasets: [{
                label: 'Compatibility',
                data: values,
                backgroundColor: 'rgba(139, 0, 53, 0.3)',
                borderColor: '#D4AF37',
                borderWidth: 2,
                pointBackgroundColor: '#D4AF37',
                pointBorderColor: '#FFB6C1',
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        color: '#f0e6e8',
                        backdropColor: 'transparent',
                        stepSize: 20
                    },
                    grid: { color: 'rgba(255,182,193,0.15)' },
                    angleLines: { color: 'rgba(255,182,193,0.15)' },
                    pointLabels: {
                        color: '#FFB6C1',
                        font: { size: 11, family: 'Inter' }
                    }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

function renderCategoryScores(scores) {
    const container = document.getElementById('category-grid');
    container.innerHTML = '';
    for (const [category, score] of Object.entries(scores)) {
        const label = category.charAt(0).toUpperCase() + category.slice(1).replace(/_/g, ' ');
        const card = document.createElement('div');
        card.className = 'category-card fade-in-up';
        card.innerHTML = `
            <div class="category-label">${label}</div>
            <div class="category-score-value">${score}%</div>
            <div class="category-bar">
                <div class="category-bar-fill" style="width: ${score}%"></div>
            </div>
        `;
        container.appendChild(card);
    }
}

function renderList(containerId, items, type) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    for (const item of items) {
        const li = document.createElement('li');
        li.className = `${type}-item fade-in-up`;
        li.textContent = typeof item === 'string' ? item : JSON.stringify(item);
        container.appendChild(li);
    }
}

function renderRisks(risks) {
    const container = document.getElementById('risks-list');
    container.innerHTML = '';
    if (risks.length === 0) {
        container.innerHTML = '<p class="no-data">No significant risk factors identified.</p>';
        return;
    }
    for (const risk of risks) {
        const div = document.createElement('div');
        const severity = (risk.severity || 'medium').toLowerCase();
        div.className = `risk-card severity-${severity} fade-in-up`;
        div.innerHTML = `
            <div class="risk-header">
                <span class="risk-severity">${severity.toUpperCase()}</span>
                <span class="risk-title">${risk.risk || risk.title || 'Risk'}</span>
            </div>
            <p class="risk-mitigation">${risk.mitigation || risk.description || ''}</p>
        `;
        container.appendChild(div);
    }
}

function renderAgentPerspectives(perspectives) {
    const container = document.getElementById('perspectives-list');
    container.innerHTML = '';
    for (const agent of perspectives) {
        const details = document.createElement('details');
        details.className = 'agent-accordion fade-in-up';
        const score = agent.compatibility_score !== undefined ? agent.compatibility_score : '?';
        details.innerHTML = `
            <summary>
                <span class="agent-acc-name">${agent.agent_name || 'Agent'}</span>
                <span class="agent-acc-score">${score}%</span>
                <span class="agent-acc-confidence">${agent.confidence || ''}</span>
            </summary>
            <div class="agent-acc-body">
                <p class="agent-acc-perspective"><strong>Perspective:</strong> ${agent.perspective || ''}</p>
                <div class="agent-acc-analysis">${agent.analysis || ''}</div>
                ${agent.strengths && agent.strengths.length ? '<div class="agent-acc-strengths"><strong>Strengths:</strong><ul>' + agent.strengths.map(s => `<li>${s}</li>`).join('') + '</ul></div>' : ''}
                ${agent.concerns && agent.concerns.length ? '<div class="agent-acc-concerns"><strong>Concerns:</strong><ul>' + agent.concerns.map(c => `<li>${c}</li>`).join('') + '</ul></div>' : ''}
            </div>
        `;
        container.appendChild(details);
    }
}

function renderObserverInsights(observers) {
    const container = document.getElementById('observers-list');
    container.innerHTML = '';
    for (const obs of observers) {
        const details = document.createElement('details');
        details.className = 'observer-accordion fade-in-up';
        details.innerHTML = `
            <summary>
                <span class="observer-acc-name">${obs.observer_name || 'Observer'}</span>
                <span class="observer-acc-role">${obs.role || ''}</span>
            </summary>
            <div class="observer-acc-body">
                <p>${obs.findings || ''}</p>
            </div>
        `;
        container.appendChild(details);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('try-again-btn').addEventListener('click', () => {
        showView('form-view');
    });
});
