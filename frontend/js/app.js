const views = ['form-view', 'progress-view', 'report-view'];

function showView(viewId) {
    views.forEach(id => {
        document.getElementById(id).classList.add('hidden');
    });
    document.getElementById(viewId).classList.remove('hidden');
    window.scrollTo(0, 0);
}

// Create floating heart particles
function createHearts() {
    const container = document.createElement('div');
    container.className = 'hearts-container';
    for (let i = 0; i < 12; i++) {
        const heart = document.createElement('div');
        heart.className = 'heart-particle';
        heart.innerHTML = '\u2764';
        heart.style.left = Math.random() * 100 + '%';
        heart.style.animationDelay = Math.random() * 8 + 's';
        heart.style.animationDuration = (8 + Math.random() * 8) + 's';
        heart.style.fontSize = (12 + Math.random() * 20) + 'px';
        container.appendChild(heart);
    }
    document.body.appendChild(container);
}

document.addEventListener('DOMContentLoaded', () => {
    createHearts();
    showView('form-view');
});
