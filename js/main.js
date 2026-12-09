const challengeIds = [
    'challenge1', 'challenge2', 'challenge3', 'challenge4',
    'challenge5', 'challenge6', 'challenge7'
];

function loadCompletedChallenges() {
    try {
        const stored = JSON.parse(localStorage.getItem('completedChallenges') || '[]');
        if (!Array.isArray(stored)) return [];
        return [...new Set(stored.filter(challenge => challengeIds.includes(challenge)))];
    } catch {
        return [];
    }
}

let completedChallenges = loadCompletedChallenges();


async function checkFlag(challenge, flag) {
    try {
        const response = await fetch('/api/verify_flag', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ challenge, flag })
        });
        if (response.status === 401) return false;
        if (!response.ok) throw new Error('Flag verification failed');
        const result = await response.json();
        return result.correct === true;
    } catch {
        showNotification('error', 'Unable to reach the flag verification service.');
        return null;
    }
}

// Update UI to show completed challenges and progress
function updateCompletedChallenges() {
    // Update challenge cards
    completedChallenges.forEach(challenge => {
        const challengeElement = document.querySelector(`[data-challenge="${challenge}"]`);
        if (challengeElement) {
            challengeElement.classList.add('challenge-solved');
        }
    });

    // Update progress bar and text
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    
    if (progressBar && progressText) {
        const totalChallenges = challengeIds.length;
        const completedCount = Math.min(completedChallenges.length, totalChallenges);
        const progressPercentage = (completedCount / totalChallenges) * 100;
        
        progressBar.style.width = `${Math.min(progressPercentage, 100)}%`;
        progressText.textContent = `${completedCount}/${totalChallenges}`;

        // Add completion effects when all challenges are completed
        if (completedCount === totalChallenges) {
            progressBar.classList.add('animate-pulse');
            if (typeof showNotification === 'function') {
                showNotification('success', '🎉 Congratulations! You\'ve completed all challenges!');
            }
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    updateCompletedChallenges();
});

// Update progress when a challenge is completed
function updateProgress(challenge) {
    if (challengeIds.includes(challenge) && !completedChallenges.includes(challenge)) {
        completedChallenges.push(challenge);
        try {
            localStorage.setItem('completedChallenges', JSON.stringify(completedChallenges));
        } catch {
            // Keep the current page's progress visible if storage is unavailable.
        }
        updateCompletedChallenges();
    }
}
