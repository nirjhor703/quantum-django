document.addEventListener('DOMContentLoaded', function () {
    const sidebar = document.querySelector('.sidebar');
    const mainWrapper = document.querySelector('.main-wrapper');
    const header = document.querySelector('.header');
    const toggleBtn = document.getElementById('sidebarToggle');
    const isMobile = window.innerWidth <= 768;

    // --- INITIAL STATE LOGIC ---
    if (isMobile) {
        // Always force closed on mobile reload
        sidebar.classList.add('collapsed');
        updateLayout('60px');
    } else {
        // Desktop: Check localStorage to see if it was open or closed before reload
        const savedState = localStorage.getItem('sidebarState');
        if (savedState === 'expanded') {
            sidebar.classList.remove('collapsed');
            updateLayout('260px');
        } else {
            sidebar.classList.add('collapsed');
            updateLayout('60px');
        }
    }

    // --- TOGGLE CLICK LOGIC ---
    toggleBtn.addEventListener('click', function () {
        sidebar.classList.toggle('collapsed');
        const isCollapsed = sidebar.classList.contains('collapsed');
        const newWidth = isCollapsed ? '60px' : '260px';

        updateLayout(newWidth);

        // Desktop: Save the choice for the next reload
        if (!isMobile) {
            localStorage.setItem('sidebarState', isCollapsed ? 'collapsed' : 'expanded');
        }
    });

    // --- HELPER FUNCTION TO MOVE CONTENT ---
    function updateLayout(width) {
        if (mainWrapper) mainWrapper.style.marginLeft = width;
        if (header) header.style.left = width;
    }

    // --- SUBMENU TOGGLE (INDEPENDENT) ---
    const toggles = document.querySelectorAll('.submenu-toggle');
    toggles.forEach(toggle => {
        toggle.addEventListener('click', function (e) {
            e.preventDefault();
            const parent = this.parentElement;
            
            // Toggle only the clicked submenu (others stay open)
            parent.classList.toggle('open');

            // If user opens a submenu while sidebar is mini, expand it
            if (sidebar.classList.contains('collapsed')) {
                sidebar.classList.remove('collapsed');
                updateLayout('260px');
                if (!isMobile) localStorage.setItem('sidebarState', 'expanded');
            }
        });
    });
});