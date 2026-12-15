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
        'Notifications': '通知',
        'View all alerts →': 'すべてのアラートを見る →',
        'No alerts. All products are well stocked.': 'アラートはありません。在庫は十分です。',
        'All products are well stocked. No alerts.': '在庫は十分です。アラートはありません。',
        'is out of stock': 'は在庫切れです',
        'is low on stock': 'は在庫不足です',
        'Product List': '商品一覧',
        'Clear': 'クリア',
        'Out of Stock': '在庫切れ',
        'Low Stock': '在庫不足',
        'OK': 'OK',
        'No products yet.': 'まだ商品がありません。',
        'Best Selling Products': '売れ筋商品',
        'Stock Value in Shelf': '棚卸在庫金額',
        'Items Sold (OUT)': '販売数 (出庫)',
        'Sales Value (¥)': '売上金額 (¥)',
        'Profit (¥)': '利益 (¥)',
        'Sold Qty': '販売数量',
        'Month': '月',
        'No sales yet.': 'まだ売上がありません。',
        'Save Movement': '入出庫を保存',
        'Type (IN / OUT)': '種類 (入庫 / 出庫)',
        'Quantity': '数量',
        'Note': 'メモ',
        'Date': '日付',
        'Product': '商品',
        'Type': '種類',
        'Qty': '数量',
        'Name': '名前',
        'Code': 'コード',
        'Category': 'カテゴリ',
        'Brand': 'ブランド',
        'Car Model': '車種',
        'Stock': '在庫',
        'Min Stock': '最低在庫',
        'Unit': '単位',
        'Price (¥)': '価格 (¥)',
        'Status': '状態',
        'Actions': '操作',
        'Delete Product': '商品を削除',
        'Yes, Delete': 'はい、削除します',
        'Back to Product List': '商品一覧へ戻る',
        '← Product List': '← 商品一覧',
        'No movements yet for this product.': 'この商品の履歴はまだありません。',
        'AutoStock AI': 'AutoStock AI',
        'Ask me about your stock': '在庫について聞いてください',
        'Hello! I am AutoStock AI. Ask me anything about stock, prices or products.': 'こんにちは！AutoStock AIです。在庫・価格・商品について何でも聞いてください。',
        'Send': '送信',
        'Forgot Password?': 'パスワードを忘れた場合',
        'Username or Email': 'ユーザー名またはメールアドレス',
        'Please enter your credentials to log in.': 'ログイン情報を入力してください。',
        'Automobile Parts Stock': '自動車部品在庫',
    };

    const placeholders = {
        'Search parts by name, code, brand...': '部品名・コード・ブランドで検索...',
        'Ask about stock...': '在庫について質問...',
        'Type your question...': '質問を入力...',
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
            el.placeholder = lang === 'ja' && placeholders[el.dataset.origPlaceholder]
                ? placeholders[el.dataset.origPlaceholder]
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
