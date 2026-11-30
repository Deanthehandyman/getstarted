document.addEventListener('DOMContentLoaded', function() {
    // AOS Initialization
    if (typeof AOS !== 'undefined') {
        AOS.init({ duration: 750, once: true, offset: 50 });
    }

    // Mobile Menu Toggle (with Escape, outside-click, and nav-link close)
    const menuBtn = document.getElementById('mobile-menu-btn');
    const navMenu = document.getElementById('nav-menu');
    if (menuBtn && navMenu) {
        menuBtn.setAttribute('role', 'button');
        menuBtn.setAttribute('tabindex', '0');
        menuBtn.setAttribute('aria-expanded', 'false');

        const setOpen = (open) => {
            navMenu.classList.toggle('active', open);
            menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
            const spans = menuBtn.querySelectorAll('span');
            if (spans.length === 3) {
                if (open) {
                    spans[0].style.transform = 'rotate(45deg) translate(7px, 7px)';
                    spans[1].style.opacity = '0';
                    spans[2].style.transform = 'rotate(-45deg) translate(7px, -7px)';
                } else {
                    spans[0].style.transform = 'none';
                    spans[1].style.opacity = '1';
                    spans[2].style.transform = 'none';
                }
            }
        };

        menuBtn.addEventListener('click', () => setOpen(!navMenu.classList.contains('active')));
        menuBtn.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                setOpen(!navMenu.classList.contains('active'));
            }
        });
        navMenu.querySelectorAll('a').forEach((link) => {
            link.addEventListener('click', () => setOpen(false));
        });
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && navMenu.classList.contains('active')) {
                setOpen(false);
            }
        });
        document.addEventListener('click', (e) => {
            if (navMenu.classList.contains('active') && !navMenu.contains(e.target) && !menuBtn.contains(e.target)) {
                setOpen(false);
            }
        });
    }

    // Back to Top Button
    if (!document.getElementById('back-to-top')) {
        const backToTop = document.createElement('button');
        backToTop.innerHTML = '↑';
        backToTop.id = 'back-to-top';
        backToTop.setAttribute('aria-label', 'Back to top');
        document.body.appendChild(backToTop);

        window.addEventListener('scroll', function() {
            backToTop.style.display = window.scrollY > 300 ? 'block' : 'none';
        }, { passive: true });

        backToTop.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
});
