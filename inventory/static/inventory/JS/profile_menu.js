// YouTube-style profile popup: click the avatar to open, click outside to close.
document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('profileBtn');
    const menu = document.getElementById('profileMenu');
    if (!btn || !menu) return;

    btn.addEventListener('click', function (event) {
        event.stopPropagation();
        menu.classList.toggle('open');
    });

    document.addEventListener('click', function (event) {
        if (!menu.contains(event.target)) {
            menu.classList.remove('open');
        }
    });
});
