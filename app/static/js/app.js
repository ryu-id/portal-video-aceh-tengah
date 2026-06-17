// Portal Video Aceh Tengah — App Shell v2
// Fitur: smooth scroll, keyboard shortcuts, skeleton loading, scroll animations

(function() {
    'use strict';

    // ── Dark mode (always dark) ──
    document.documentElement.classList.add('dark');

    // ── Smooth scroll for anchor links ──
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', e => {
            const id = link.getAttribute('href').slice(1);
            const target = document.getElementById(id);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // ── Lazy loading for images ──
    document.querySelectorAll('img[loading="lazy"]').forEach(img => {
        if ('loading' in HTMLImageElement.prototype) {
            img.src = img.dataset.src || img.src;
        }
    });

    // ── Fade-in on scroll ──
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.05, rootMargin: '20px' });

    document.querySelectorAll('.video-card, .stat-card, .cat-card, .glass-card, .opd-header').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(12px)';
        el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(el);
    });

    // Override for already-visible items
    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll('.fade-in').forEach(el => {
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        });
    });

    // ── Flash message auto-dismiss ──
    document.querySelectorAll('.flash-msg').forEach(el => {
        setTimeout(() => {
            el.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
            el.style.opacity = '0';
            el.style.transform = 'translateY(-8px)';
            setTimeout(() => el.remove(), 300);
        }, 5000);
    });

    // ── Active nav link ──
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPath.startsWith(href) && href !== '/') {
            link.classList.add('active');
        }
    });

})();
