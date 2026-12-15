// AutoStock EN / Japanese toggle
(function () {
    const dict = {
        'Dashboard': 'ダッシュボード',
        'Products': '商品一覧',
        'Add Product': '商品追加',
        'Stock IN / OUT': '入出庫',
        'Movement History': '入出庫履歴',
        'Low Stock Alerts': '在庫不足アラート',
        'Sales Report': '売上レポート',
        'AI Chatbot': 'AIチャットボット',
        'Search': '検索',
        'Logout': 'ログアウト',
        'TOTAL PRODUCTS': '商品数',
        'TOTAL STOCK': '総在庫',
        'LOW STOCK': '在庫不足',
        "TODAY'S MOVEMENTS": '今日の入出庫',
        'registered parts': '登録部品',
        'items in stock': '在庫アイテム',
        'products need reorder': '要発注商品',
        'Monthly Stock Movements (Last 6 Months)': '月別入出庫（過去6ヶ月）',
        'Recent Movements': '最近の入出庫',
        'Quick Actions': 'クイック操作',
        '+ Stock IN / OUT': '+ 入出庫',
        '+ Add Product': '+ 商品追加',
        'No movements yet.': 'まだ履歴がありません。',
        'No low stock products.': '在庫不足の商品はありません。',
        'DATE': '日付',
        'PRODUCT': '商品',
        'TYPE': '種類',
        'QTY': '数量',
        'NAME': '名前',
        'CODE': 'コード',
        'CATEGORY': 'カテゴリ',
        'BRAND': 'ブランド',
        'CAR MODEL': '車種',
        'STOCK': '在庫',
        'UNIT': '単位',
        'PRICE (¥)': '価格 (¥)',
        'STATUS': '状態',
        'ACTIONS': '操作',
        'Edit': '編集',
        'Delete': '削除',
        'All Categories': 'すべてのカテゴリ',
        'Filter': '絞り込み',
        'Total Sales Value': '総売上',
        'Total Profit': '総利益',
        'Items Sold': '販売数',
        'Stock Value': '在庫金額',
        'Best Sellers': '売れ筋商品',
        'Monthly Sales': '月別売上',
        'Download Stock Report (PDF)': '在庫レポート (PDF)',
        'Save': '保存',
        'Cancel': 'キャンセル',
        'Submit': '送信',
        'Login': 'ログイン',
        'Username': 'ユーザー名',
        'Password': 'パスワード',
    };

    const originals = new WeakMap();

    function translate(lang) {
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        const nodes = [];
        while (walker.nextNode()) nodes.push(walker.currentNode);
        nodes.forEach(function (node) {
            const text = node.nodeValue.trim();
            if (!text) return;
            if (!originals.has(node)) originals.set(node, node.nodeValue);
            const orig = originals.get(node).trim();
            if (lang === 'ja' && dict[orig]) {
                node.nodeValue = node.nodeValue.replace(text, dict[orig]);
            } else if (lang === 'en') {
                node.nodeValue = originals.get(node);
            }
        });
        document.querySelectorAll('input[placeholder]').forEach(function (el) {
            if (!el.dataset.origPlaceholder) el.dataset.origPlaceholder = el.placeholder;
            el.placeholder = lang === 'ja'
                ? '部品名・コード・ブランドで検索...'
                : el.dataset.origPlaceholder;
        });
        const btn = document.getElementById('lang-toggle');
        if (btn) btn.textContent = lang === 'ja' ? 'EN' : '日本語';
        localStorage.setItem('autostock-lang', lang);
    }

    document.addEventListener('DOMContentLoaded', function () {
        const saved = localStorage.getItem('autostock-lang') || 'en';
        if (saved === 'ja') translate('ja');
        else {
            const btn = document.getElementById('lang-toggle');
            if (btn) btn.textContent = '日本語';
        }
        const btn = document.getElementById('lang-toggle');
        if (btn) {
            btn.addEventListener('click', function () {
                const current = localStorage.getItem('autostock-lang') || 'en';
                translate(current === 'ja' ? 'en' : 'ja');
            });
        }
    });
})();
