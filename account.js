// The reservation page and the account dashboard share browser-local bookings.
(() => {
    const list = document.querySelector('#stay-list');
    const labels = {upcoming:'투숙 예정', current:'투숙 중', past:'투숙 완료'};
    const note = document.querySelector('.account-note');
    const defaultNote = note.textContent;
    function refresh() {
        let entries;
        try {
            entries = JSON.parse(localStorage.getItem('haevichi.demo.reservations') || '[]');
            if (!Array.isArray(entries)) throw new Error();
            note.textContent = defaultNote;
        } catch {
            note.textContent = '이 브라우저의 체험 예약 내역을 불러올 수 없습니다.';
            return;
        }
        const today = new Date(Date.now() + 9 * 3600000).toISOString().slice(0,10);
        const status = entry => today < entry.arrival ? 'upcoming' : today < entry.departure ? 'current' : 'past';
        document.querySelector('[data-total]').textContent = entries.length;
        document.querySelectorAll('[data-count]').forEach(el => {
            el.textContent = entries.filter(entry => status(entry) === el.dataset.count).length;
        });
        if (!list) return;
        const filter = location.hash.slice(1);
        const filtered = Object.hasOwn(labels,filter);
        document.querySelectorAll('#bookings nav a').forEach(link => {
            if (link.hash === (filtered ? location.hash : '#bookings')) link.setAttribute('aria-current','page');
            else link.removeAttribute('aria-current');
        });
        list.replaceChildren();
        for (const entry of entries) {
            const state = status(entry);
            if (filtered && state !== filter) continue;
            const article = document.createElement('article');
            const title = document.createElement('strong');
            title.textContent = [labels[state], entry.hotel, entry.unit].filter(Boolean).join(' · ');
            const description = document.createElement('p');
            description.textContent = entry.arrival + ' — ' + entry.departure + ' · 객실 ' + entry.room + ' · 성인 ' + entry.adult + ' · 어린이 ' + entry.child;
            article.append(title,description);
            const cancel = document.createElement('button');
            cancel.textContent = '예약 취소';
            cancel.onclick = () => {
                if (!confirm('선택한 체험 예약을 취소하시겠습니까?')) return;
                const msg = document.querySelector('#stay-message');
                try {
                    const saved = JSON.parse(localStorage.getItem('haevichi.demo.reservations') || '[]');
                    const index = saved.findIndex(x => entry.id ? x.id === entry.id : JSON.stringify(x) === JSON.stringify(entry));
                    if (index === -1) { refresh(); return; }
                    saved.splice(index,1);
                    localStorage.setItem('haevichi.demo.reservations', JSON.stringify(saved));
                    refresh();
                    msg.textContent = '예약을 취소했습니다.';
                } catch { msg.textContent = '취소하지 못했습니다.'; }
            };
            article.append(cancel);
            list.append(article);
        }
        if (!list.children.length) list.textContent = '해당하는 예약이 없습니다.';
    }
    function showFilter() {
        refresh();
        if (list && location.hash) document.querySelector('#bookings').scrollIntoView();
    }
    window.addEventListener('hashchange',showFilter);
    window.addEventListener('pageshow',refresh);
    window.addEventListener('storage',refresh);

    showFilter();
})();
