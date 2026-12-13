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

// Staggered scroll reveals (crew #4). The hidden start state (.rv) is added
// here in JS only — with JS off nothing is ever hidden — and the whole block
// is skipped under prefers-reduced-motion. Elements already on screen at
// load are left untouched (no flash). Transform/opacity only, so no layout
// shift; classes are removed again after each reveal so the elements' own
// hover transitions behave exactly as before.
document.addEventListener('DOMContentLoaded', function() {
    if (!('IntersectionObserver' in window)) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var els = document.querySelectorAll('.service-card:not([data-aos]), .faq-item:not([data-aos]), .city-card:not([data-aos]), .trust-badge');
    if (!els.length) return;
    var io = new IntersectionObserver(function(entries) {
        entries.forEach(function(e) {
            if (!e.isIntersecting) return;
            var el = e.target;
            io.unobserve(el);
            el.classList.add('rv-in');
            setTimeout(function() {
                el.classList.remove('rv', 'rv-in');
                el.style.transitionDelay = '';
            }, 1100);
        });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    els.forEach(function(el) {
        if (el.getBoundingClientRect().top < window.innerHeight * 0.92) return;
        var p = el.parentNode;
        p.__rvi = (p.__rvi || 0) + 1;
        el.style.transitionDelay = Math.min((p.__rvi - 1) * 70, 350) + 'ms';
        el.classList.add('rv');
        io.observe(el);
    });
});
