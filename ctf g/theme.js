(() => {
    const button = document.getElementById('theme-toggle');
    if (!button || !window.feather) return;

    try {
        if (localStorage.getItem('cyberseek-theme') === 'light') {
            document.documentElement.classList.add('light-theme');
        }
    } catch {}

    const updateButton = () => {
        const isLight = document.documentElement.classList.contains('light-theme');
        button.setAttribute('aria-label', `Switch to ${isLight ? 'dark' : 'light'} theme`);
        button.title = `Switch to ${isLight ? 'dark' : 'light'} theme`;
        button.innerHTML = `<i data-feather="${isLight ? 'moon' : 'sun'}"></i>`;
        feather.replace();
    };

    button.addEventListener('click', () => {
        const isLight = document.documentElement.classList.toggle('light-theme');
        try {
            localStorage.setItem('cyberseek-theme', isLight ? 'light' : 'dark');
        } catch {}
        updateButton();
    });

    updateButton();
})();