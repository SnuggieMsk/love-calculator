let totalCompleted = 0;
const TOTAL_AGENTS = 21;

function startAnalysis(boy, girl) {
    totalCompleted = 0;
    updateProgressBar(0);
    resetAgentCards();

    fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ boy, girl })
    }).then(response => {
        if (!response.ok) {
            throw new Error('Server returned ' + response.status);
        }
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        let eventType = '';
        let eventData = '';

        function read() {
            reader.read().then(({ done, value }) => {
                if (done) {
                    // Process any remaining data in buffer
                    if (eventType && eventData) {
                        try { handleEvent(eventType, JSON.parse(eventData)); } catch(e) { console.error('Parse error:', e); }
                    }
                    return;
                }
                buffer += decoder.decode(value, { stream: true });

                // Parse SSE events from buffer - handle both \r\n and \n
                const lines = buffer.split(/\r?\n/);
                buffer = lines.pop(); // keep incomplete line

                for (const line of lines) {
                    const trimmed = line.trim();
                    if (trimmed.startsWith('event:')) {
                        eventType = trimmed.slice(6).trim();
                    } else if (trimmed.startsWith('data:')) {
                        eventData = trimmed.slice(5).trim();
                    } else if (trimmed === '') {
                        // Empty line = end of event
                        if (eventType && eventData) {
                            try {
                                handleEvent(eventType, JSON.parse(eventData));
                            } catch(e) {
                                console.error('SSE parse error:', e, eventData);
                            }
                        }
                        eventType = '';
                        eventData = '';
                    }
                }
                read();
            }).catch(err => {
                console.error('Stream read error:', err);
            });
        }
        read();
    }).catch(err => {
        console.error('Analysis failed:', err);
        alert('Analysis failed. Please check your API key and try again.');
        showView('form-view');
    });
}

function handleEvent(event, data) {
    switch (event) {
        case 'phase':
            setPhase(data.phase, data.total_agents);
            break;
        case 'agent_start':
            setAgentRunning(data.agent);
            break;
        case 'agent_complete':
            totalCompleted++;
            setAgentComplete(data.agent, data.score, data.summary);
            updateProgressBar(totalCompleted);
            break;
        case 'agent_error':
            totalCompleted++;
            setAgentError(data.agent, data.message);
            updateProgressBar(totalCompleted);
            break;
        case 'report':
            window._reportData = data;
            break;
        case 'done':
            setTimeout(() => {
                showView('report-view');
                renderReport(window._reportData);
            }, 800);
            break;
    }
}

function setPhase(phase, totalAgents) {
    const label = document.getElementById('phase-label');
    const phases = {
        'debate': 'Debate Phase - 15 AI Agents Analyzing...',
        'observation': 'Observer Phase - 5 Agents Synthesizing...',
        'orchestration': 'Final Synthesis - Compiling Report...'
    };
    label.textContent = phases[phase] || phase;
    label.className = 'phase-label fade-in-up';
}

function setAgentRunning(agentName) {
    const card = document.querySelector(`[data-agent="${agentName}"]`);
    if (!card) return;
    card.classList.remove('waiting');
    card.classList.add('running', 'shimmer');
    card.querySelector('.agent-status').textContent = 'Analyzing...';
}

function setAgentComplete(agentName, score, summary) {
    const card = document.querySelector(`[data-agent="${agentName}"]`);
    if (!card) return;
    card.classList.remove('running', 'shimmer');
    card.classList.add('complete');
    card.querySelector('.agent-status').textContent = 'Complete';
    if (score !== null && score !== undefined) {
        card.querySelector('.agent-score').textContent = score + '%';
        card.querySelector('.agent-score').classList.add('visible');
    }
    const summaryEl = card.querySelector('.agent-summary');
    if (summaryEl && summary) {
        summaryEl.textContent = summary;
        summaryEl.classList.add('visible');
    }
}

function setAgentError(agentName, message) {
    const card = document.querySelector(`[data-agent="${agentName}"]`);
    if (!card) return;
    card.classList.remove('running', 'shimmer');
    card.classList.add('error');
    card.querySelector('.agent-status').textContent = 'Error';
}

function updateProgressBar(count) {
    const pct = Math.round((count / TOTAL_AGENTS) * 100);
    const bar = document.getElementById('progress-fill');
    const text = document.getElementById('progress-text');
    if (bar) bar.style.width = pct + '%';
    if (text) text.textContent = `${count} / ${TOTAL_AGENTS} agents complete`;
}

function resetAgentCards() {
    document.querySelectorAll('.agent-card').forEach(card => {
        card.className = 'agent-card waiting';
        card.querySelector('.agent-status').textContent = 'Waiting...';
        card.querySelector('.agent-score').textContent = '';
        card.querySelector('.agent-score').classList.remove('visible');
        const summary = card.querySelector('.agent-summary');
        if (summary) {
            summary.textContent = '';
            summary.classList.remove('visible');
        }
    });
}
