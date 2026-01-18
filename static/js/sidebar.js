document.addEventListener('DOMContentLoaded', function () {
    const sidebar = document.querySelector('.sidebar');
    const mainWrapper = document.querySelector('.main-wrapper');
    const header = document.querySelector('header');
    const toggleBtn = document.getElementById('sidebarToggle');

    toggleBtn.addEventListener('click', function () {
        sidebar.classList.toggle('collapsed');
    
        if(sidebar.classList.contains('collapsed')) {
            mainWrapper.style.left = '60px';
            if(header) header.style.left = '60px';
        } else {
            mainWrapper.style.left = '260px';
            if(header) header.style.left = '260px';
        }
    });
    

    // Submenu toggle
    const toggles = document.querySelectorAll('.submenu-toggle');
    toggles.forEach(toggle => {
        toggle.addEventListener('click', function (e) {
            e.preventDefault();
            const parent = this.parentElement;
            parent.classList.toggle('open');

            toggles.forEach(other => {
                if (other !== this) other.parentElement.classList.remove('open');
            });
        });
    });
});
