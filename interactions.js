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

const destinations = ['offer','rooms','rooms','dining','concierge','facility','membership'];
all('.main-menu a, .lang-btn > a').forEach(link => {
    const item = link.parentElement;
    const sub = link.nextElementSibling;
    if (sub && (!sub.matches('.depth3') || mobile.matches)) expand(link, false);
    link.onclick = e => {
        e.preventDefault();
        if (sub && (!sub.matches('.depth3') || mobile.matches)) {
            const open = !item.classList.contains('active');
            collapse(sub.matches('.depth3') ? item.parentElement : header);
            expand(link, open);
            return;
        }
        const top = link.closest('.main-menu > li');
        const index = all('.main-menu > li').indexOf(top);
        const section = one('.' + destinations[index] + '-wrap');
        if (section) {
            const category = link.closest('.depth2 > li');
            const tab = index === 5 ? [...category.parentElement.children].indexOf(category) : index === 4 ? 1 : index - 1;
            section.querySelectorAll('.tab-menu button')[tab]?.click();
            menu(false);
            section.scrollIntoView();
        }
    };
});
all('.lang-list a').forEach(link => link.onclick = e => {
    e.preventDefault();
    one('.lang-btn > a span').textContent = link.textContent;
    collapse();
});

all('.tab-menu').forEach((list, group) => {
    const tabs = [...list.querySelectorAll('button')];
    const panels = list.closest('section').querySelectorAll('.room-type-wrap > div, .facility-list-wrap > div, .concierge-list-wrap > div');
    list.setAttribute('role','tablist');
    function select(index) {
        tabs.forEach((tab, i) => {
            const active = i === index;
            tab.parentElement.classList.toggle('active', active);
            tab.setAttribute('aria-selected', active);
            tab.tabIndex = active ? 0 : -1;
            panels[i].classList.toggle(group === 1 ? 'active' : 'on', active);
            panels[i].hidden = !active;
        });
        panels[index].swiper?.update();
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
all('.hotel-resort-list a').forEach(a => hotel.add(new Option(a.textContent)));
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
        promo.value = one('#promo-code').value;
        return;
    }
    try {
        const entries = JSON.parse(localStorage.getItem(storageKey) || '[]');
        if (!entries.length) records.textContent = '저장된 예약이 없습니다.';
        entries.forEach((entry, i) => {
            const summary = document.createElement('p');
            summary.textContent = [entry.hotel, entry.arrival + ' ~ ' + entry.departure,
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
    try {
        const entries = JSON.parse(localStorage.getItem(storageKey) || '[]');
        localStorage.setItem(storageKey, JSON.stringify([data, ...entries]));
    } catch {
        statusLine.textContent = '브라우저 저장 공간을 확인해 주세요.';
        return;
    }
    one('.select-hotel a').textContent = data.hotel;
    one('.select-date a').textContent = data.arrival + ' ~ ' + data.departure;
    for (const field of ['room','adult','child']) {
        one('.select-' + field + ' span').textContent = data[field];
    }
    one('#promo-code').value = data.promo;
    showBookings(true);
    statusLine.textContent = '체험 예약을 저장했습니다.';
    dialog.scrollTop = 0;
};

all('.re-right button, .re-data a, .re-data span, .rooms-wrap .btn a, header a').forEach(el => {
    const history = el.textContent.trim() === '예약조회';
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
        showBookings(history);
        const field = el.closest('.re-data')?.classList[1]?.replace('select-', '');
        if (field) form.elements[field === 'date' ? 'arrival' : field]?.focus();
    };
});
