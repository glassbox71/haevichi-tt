const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const header = one('header');
const hamburger = one('.ham-btn');
const mobile = matchMedia('(max-width:1279px)');

function expand(link, open) {
    link.parentElement.classList.toggle('active', open);
    link.setAttribute('aria-expanded', open);
}
function collapse(root = header) {
    root.querySelectorAll('a[aria-expanded]').forEach(link => expand(link, false));
}
function menu(open) {
    collapse();
    header.classList.toggle('menu-open', open);
    hamburger.setAttribute('aria-expanded', open);
}
hamburger.onclick = () => {
    menu(true);
    one('.close-btn').focus();
};
one('.close-btn').onclick = () => {
    menu(false);
    hamburger.focus();
};
mobile.onchange = () => menu(false);
document.addEventListener('click', e => {
    if (!header.contains(e.target)) menu(false);
});
document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !one('dialog[open]')) {
        const trigger = mobile.matches ? hamburger : one('header a[aria-expanded=true]');
        menu(false);
        trigger?.focus();
    }
});

all('.main-menu a, .lang-btn > a').forEach(link => {
    const item = link.parentElement;
    const sub = link.nextElementSibling;
    if (!sub) return;

    const isCategory = sub.matches('.depth3');
    function syncToggle() {
        if (isCategory && !mobile.matches) link.removeAttribute('aria-expanded');
        else expand(link, false);
    }
    syncToggle();
    if (isCategory) mobile.addEventListener('change', syncToggle);
    if (!isCategory) {
        item.onpointerenter = e => {
            if (mobile.matches || e.pointerType !== 'mouse') return;
            collapse();
            expand(link, true);
        };
        item.onpointerleave = e => {
            if (!mobile.matches && e.pointerType === 'mouse') expand(link, false);
        };
    }
    link.onclick = e => {
        if (!mobile.matches && isCategory) return;
        if (!mobile.matches && link.getAttribute('href') !== '#' &&
            (e.pointerType !== 'touch' || item.classList.contains('active'))) return;
        e.preventDefault();
        if (!mobile.matches && e.pointerType === 'mouse') return;
        const open = !item.classList.contains('active');
        collapse(isCategory ? item.parentElement : header);
        expand(link, open);
    };
});

all('.tab-menu').forEach((list, group) => {
    const tabs = [...list.querySelectorAll('button')];
    const panels = list.closest('section').querySelectorAll('.room-type-wrap > div, .facility-list-wrap > div, .concierge-list-wrap > div, .detail-panels > div');
    list.setAttribute('role','tablist');
    function select(index) {
        tabs.forEach((tab, i) => {
            const active = i === index;
            tab.parentElement.classList.toggle('active', active);
            tab.setAttribute('aria-selected', active);
            tab.tabIndex = active ? 0 : -1;
            panels[i].classList.toggle(list.closest('.facility-wrap') ? 'active' : 'on', active);
            panels[i].hidden = !active;
        });
        if (tabs[index].dataset.list) {
            const more = one('.rooms-wrap .more-btn a');
            more.href = tabs[index].dataset.list;
            more.textContent = tabs[index].textContent.trim() + ' 객실 전체보기';
        }
        const slider = panels[index].swiper;
        if (slider) {
            slider.update();
            slider.slideToLoop(0, 0);
        }
        window.AOS?.refresh();
    }
    tabs.forEach((tab, i) => {
        tab.id ||= 'tab-' + group + '-' + i;
        const panel = panels[i];
        panel.id = tab.getAttribute('aria-controls') || tab.id + '-panel';
        panel.setAttribute('role','tabpanel');
        panel.setAttribute('aria-labelledby',tab.id);
        tab.setAttribute('role','tab');
        tab.setAttribute('aria-controls',panel.id);
        tab.onclick = () => select(i);
        tab.onkeydown = e => {
            const next = {ArrowRight:i+1, ArrowLeft:i-1, Home:0, End:tabs.length-1}[e.key];
            if (next === undefined) return;
            e.preventDefault();
            const target = tabs[(next + tabs.length) % tabs.length];
            target.click();
            target.focus();
        };
    });
    select(0);
});

const dialog = one('#booking');
const form = one('#booking form');
const {hotel, arrival, departure, promo} = form.elements;
const records = one('#records');
const statusLine = one('#booking [role=status]');
const storageKey = 'haevichi.demo.reservations';
const review = one('#booking .review');
const unit = form.elements.unit;
const nextStep = one('#booking form > button');
function editBooking() {
    review.hidden = true;
    nextStep.hidden = false;
}
function setRooms(selected = '') {
    unit.replaceChildren(new Option('유형 미지정', ''));
    const kind = ['', 'hotel', 'resort'][hotel.selectedIndex];
    if (!kind) return;
    all('.depth3 a[href*="/' + kind + '-rooms-"], .depth3 a[href^="' + kind + '-rooms-"]').forEach(a => {
        const label = a.textContent.trim();
        unit.add(new Option(label, label, false, label === selected));
    });
}
hotel.onchange = () => setRooms();
form.oninput = editBooking;
one('#booking .modify').onclick = editBooking;
one('.dismiss').onclick = () => dialog.close();

function updateDates() {
    const today = new Date(Date.now() + 9 * 3600000).toISOString().slice(0,10);
    arrival.min = today;
    const next = new Date(arrival.value || today);
    next.setUTCDate(next.getUTCDate() + 1);
    departure.min = next.toISOString().slice(0,10);
}
arrival.oninput = updateDates;

function showBookings(history) {
    menu(false);
    statusLine.textContent = '';
    one('#booking-title').textContent = history ? '예약조회' : '객실 예약';
    form.hidden = history;
    records.replaceChildren();
    if (!dialog.open) dialog.showModal();
    if (!history) {
        updateDates();
        editBooking();
        promo.value = one('#promo-code')?.value || '';
        return;
    }
    try {
        const entries = JSON.parse(localStorage.getItem(storageKey) || '[]');
        if (!entries.length) records.textContent = '저장된 예약이 없습니다.';
        entries.forEach((entry, i) => {
            const summary = document.createElement('p');
            summary.textContent = [entry.hotel, entry.unit, entry.arrival + ' ~ ' + entry.departure,
                '객실 ' + entry.room, '성인 ' + entry.adult, '어린이 ' + entry.child, entry.promo].filter(Boolean).join(' · ');
            const cancel = document.createElement('button');
            cancel.textContent = '예약 취소';
            cancel.onclick = () => {
                if (!confirm('이 체험 예약을 취소하시겠습니까?')) return;
                try {
                    localStorage.setItem(storageKey, JSON.stringify(entries.filter((_, n) => n !== i)));
                    showBookings(true);
                } catch {
                    statusLine.textContent = '취소하지 못했습니다.';
                }
            };
            records.append(summary, cancel);
        });
    } catch {
        statusLine.textContent = '예약을 불러올 수 없습니다.';
    }
}

form.onsubmit = e => {
    e.preventDefault();
    updateDates();
    if (!form.reportValidity()) return;
    const data = Object.fromEntries(new FormData(form));
    if (review.hidden) {
        one('#booking .review p').textContent = [data.hotel, data.unit, data.arrival + ' ~ ' + data.departure,
            '객실 ' + data.room, '성인 ' + data.adult, '어린이 ' + data.child].filter(Boolean).join(' · ');
        nextStep.hidden = true;
        review.hidden = false;
        review.scrollIntoView({block:'nearest'});
        return;
    }
    try {
        const entries = JSON.parse(localStorage.getItem(storageKey) || '[]');
        localStorage.setItem(storageKey, JSON.stringify([data, ...entries]));
    } catch {
        statusLine.textContent = '브라우저 저장 공간을 확인해 주세요.';
        return;
    }
    if (one('.reservation-wrap')) {
        one('.select-hotel a').textContent = data.hotel;
        one('.select-date a').textContent = data.arrival + ' ~ ' + data.departure;
        for (const field of ['room','adult','child']) {
            one('.select-' + field + ' span').textContent = data[field];
        }
        one('#promo-code').value = data.promo;
    }
    showBookings(true);
    statusLine.textContent = '체험 예약을 저장했습니다.';
    dialog.scrollTop = 0;
};

all('.re-right button, .re-data a, .re-data span, .rooms-wrap .btn a, header a, [data-book], [data-history]').forEach(el => {
    const history = el.hasAttribute('data-history') || el.textContent.trim() === '예약조회';
    if (el.matches('header a, .rooms-wrap a') && !history && !el.textContent.includes('예약하기')) return;
    if (el.matches('span')) {
        el.tabIndex = 0;
        el.setAttribute('role','button');
        el.onkeydown = e => {
            if (['Enter',' '].includes(e.key)) {
                e.preventDefault();
                el.click();
            }
        };
    }
    el.onclick = e => {
        e.preventDefault();
        if (el.closest('.rooms-wrap')) hotel.selectedIndex = el.closest('.room-type-hotel') ? 1 : 2;
        else if (el.closest('header') && !document.body.dataset.stay) {
            const current = one('.detail-tabs [aria-selected=true]');
            if (current && ['Hotel','Resort'].includes(current.textContent)) hotel.selectedIndex = current.textContent === 'Hotel' ? 1 : 2;
        }
        const kind = el.dataset.book || document.body.dataset.stay;
        if (kind) hotel.selectedIndex = Number(kind);
        const detail = el.closest('.swiper-slide')?.querySelector('a[href*="-rooms-"]');
        const match = detail && all('.depth3 a').find(a => a.href === detail.href);
        setRooms(match?.textContent.trim() || el.dataset.unit || document.body.dataset.unit);
        showBookings(history);
        const field = el.closest('.re-data')?.classList[1]?.replace('select-', '');
        if (field) form.elements[field === 'date' ? 'arrival' : field]?.focus();
    };
});

if (document.body.classList.contains('collection')) {
    const cover = one('.cover');
    const updateHeader = () => {
        document.body.classList.toggle('scrolled', cover.getBoundingClientRect().bottom <= header.offsetHeight);
    };
    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });
    window.addEventListener('resize', updateHeader);
}
