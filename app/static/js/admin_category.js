/* =============================================================
   admin_category.js — Category list page script
   ShopHub · WATSONSK14
   ============================================================= */

(function () {
    'use strict';

    /* ===== Live search ===== */
    var input = document.getElementById('category-search');
    var tbody = document.getElementById('category-tbody');
    var noRes = document.getElementById('no-results');

    if (input && tbody) {
        input.addEventListener('input', function () {
            var query = this.value.trim().toLowerCase();
            var rows = tbody.querySelectorAll('.cat-row');
            var visible = 0;

            rows.forEach(function (row) {
                if (row.textContent.toLowerCase().includes(query)) {
                    row.style.display = '';
                    visible++;
                } else {
                    row.style.display = 'none';
                }
            });

            if (noRes) {
                noRes.style.display = visible === 0 ? 'block' : 'none';
            }
        });
    }

    /* ===== Delete buttons — event delegation ===== */
    if (tbody) {
        tbody.addEventListener('click', function (e) {
            var btn = e.target.closest('.btn-icon-delete');
            if (!btn) return;

            var name = btn.getAttribute('data-name') || '?';
            var form = btn.closest('form.delete-form');
            if (!form) return;

            if (confirm('\u26a0\ufe0f "' + name + '" kategorisini silmek istedi\u011finizden emin misiniz?\n\nBu i\u015flem geri al\u0131namaz!')) {
                form.submit();
            }
        });
    }

})();
