// Notification bell dropdown: click the bell to open, click outside to close.
document.addEventListener('DOMContentLoaded', function () {
    const btn = document.getElementById('bellBtn');
    const menu = document.getElementById('notifMenu');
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
