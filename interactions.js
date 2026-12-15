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
    if (e.key === 'Escape' && !one('#date-panel:not([hidden])')) {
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

const form = one('#booking');
const catalog = one('.room-catalog');
const pendingKey = 'haevichi.stay.search';
const bookingURL = new URL('pages/availability.html', document.currentScript.src);

all('.re-right button, .rooms-wrap .btn-pri a, [data-book]').forEach(button => {
    if (button.closest('.room-catalog')) return;
    button.onclick = event => {
        event.preventDefault();
        const detail = button.closest('.swiper-slide')?.querySelector('a[href*="-rooms-"]');
        const match = detail && all('.depth3 a').find(a => a.href === detail.href);
        const kind = button.dataset.book || document.body.dataset.stay ||
            (button.closest('.rooms-wrap') ? (button.closest('.room-type-hotel') ? 1 : 2) : '');
        if (kind) bookingURL.searchParams.set('hotel', kind);
        const room = match?.textContent.trim() || document.body.dataset.unit;
        if (room) bookingURL.searchParams.set('unit',room);
        location.assign(bookingURL);
    };
});

if (form) setupBooking();
function setupBooking() {
    const {hotel, arrival, departure} = form.elements;
    const dates = one('#date-panel');
    const trigger = one('.select-date > button');
    const confirmation = one('.confirmation');
    const params = new URLSearchParams(location.search);
    let selectedRoom = params.get('unit') || '';
    for (const [name, min, max, initial] of [['room',1,10,1],['adult',1,30,2],['child',0,20,0]]) {
        for (let n=min; n<=max; n++) form.elements[name].add(new Option(n,n,n===initial,n===initial));
    }
    if (catalog && params.has('search')) {
        try {
            const saved = JSON.parse(sessionStorage.getItem(pendingKey) || '{}');
            for (const input of form.elements) if (input.name && Object.hasOwn(saved,input.name)) input.value = saved[input.name];
        } catch { /* The search can also be completed on this page. */ }
    }
    if (catalog && params.has('arrival')) {
        for (const input of form.elements) if (input.name && params.has(input.name)) input.value = params.get(input.name);
    }
    if (catalog && ['1','2','3'].includes(params.get('hotel'))) hotel.selectedIndex = Number(params.get('hotel'));
    function updateDates() {
        const today = new Date(Date.now() + 9 * 3600000).toISOString().slice(0,10);
        arrival.min = today;
        const next = new Date(arrival.value >= today ? arrival.value : today);
        next.setUTCDate(next.getUTCDate() + 1);
        departure.min = next.toISOString().slice(0,10);
    }
    const monthBox = one('#months');
    const dayMs = 86400000;
    const iso = date => date.toISOString().slice(0, 10);
    let monthStart;

    function drawMonths() {
        const nights = (departure.valueAsNumber - arrival.valueAsNumber) / dayMs;
        one('#nights').textContent = nights > 0 ? nights + '박' : '숙박일';
        one('.prev-month').disabled = iso(monthStart).slice(0,7) <= arrival.min.slice(0,7);
        monthBox.replaceChildren();
        for (let offset = 0; offset < 2; offset++) {
            const date = new Date(monthStart);
            date.setUTCMonth(date.getUTCMonth() + offset);
            const month = date.getUTCMonth();
            const grid = document.createElement('div');
            grid.className = 'month-grid';
            grid.innerHTML = '<h3>' + date.getUTCFullYear() + '. ' + String(month + 1).padStart(2,'0') + '</h3>';
            for (const name of '일월화수목금토') {
                const weekday = document.createElement('span');
                weekday.textContent = name;
                grid.append(weekday);
            }
            while (date.getUTCMonth() === month) {
                const value = iso(date);
                const day = document.createElement('button');
                day.type = 'button';
                day.textContent = date.getUTCDate();
                day.setAttribute('aria-label', value);
                day.disabled = value < arrival.min;
                if (date.getUTCDate() === 1) day.style.gridColumnStart = date.getUTCDay() + 1;
                day.setAttribute('aria-pressed', value === arrival.value || value === departure.value);
                if (value > arrival.value && value < departure.value) day.className = 'between';
                day.onclick = () => {
                    if (!arrival.value || departure.value || value <= arrival.value) {
                        arrival.value = value;
                        departure.value = '';
                    } else {
                        departure.value = value;
                    }
                    updateDates();
                    drawMonths();
                    monthBox.querySelector('[aria-label="' + value + '"]').focus({preventScroll:true});
                };
                grid.append(day);
                date.setUTCDate(date.getUTCDate() + 1);
            }
            monthBox.append(grid);
        }
    }

    function openMonth(value) {
        monthStart = new Date((value || arrival.min).slice(0,7) + '-01');
        drawMonths();
    }
    one('.prev-month').onclick = () => { monthStart.setUTCMonth(monthStart.getUTCMonth()-1); drawMonths(); };
    one('.next-month').onclick = () => { monthStart.setUTCMonth(monthStart.getUTCMonth()+1); drawMonths(); };
    arrival.onchange = () => {
        updateDates();
        if (departure.value <= arrival.value) departure.value = '';
        openMonth(arrival.value);
    };
    departure.onchange = () => openMonth(departure.value || arrival.value);

    function dateLabel() {
        trigger.querySelector('span').textContent = arrival.value && departure.value ?
            arrival.value.replaceAll('-','.') + ' – ' + departure.value.replaceAll('-','.') : '날짜 선택';
    }
    function toggleCalendar(open) {
        dates.hidden = !open;
        trigger.setAttribute('aria-expanded',open);
        if (open) {
            updateDates();
            openMonth(arrival.value);
            dates.scrollIntoView({block:'center'});
        }
        dateLabel();
    }
    trigger.onclick = () => toggleCalendar(dates.hidden);
    one('.apply-date').onclick = () => {
        if (arrival.reportValidity() && departure.reportValidity()) {
            toggleCalendar(false);
            trigger.focus({preventScroll:true});
        }
    };
    document.addEventListener('click', e => {
        if (!dates.hidden && !e.composedPath().includes(trigger.parentElement)) toggleCalendar(false);
    });
    document.addEventListener('keydown', e => {
        if (e.key==='Escape' && !dates.hidden) {
            toggleCalendar(false);
            trigger.focus();
        }
    });
    form.addEventListener('invalid', e => {
        if (dates.contains(e.target) && dates.hidden && hotel.value) toggleCalendar(true);
    },true);
    form.noValidate = true;
    function filterRooms() {
        if (!catalog) return;
        const kind = hotel.selectedIndex;
        for (const btn of all('.room-catalog article [data-book]')) {
            btn.closest('article').hidden = !!kind && Number(btn.dataset.book)!==kind;
        }
        one('#hotel').hidden = kind!==0 && kind!==1;
        one('#resort').hidden = kind!==0 && kind!==2;
    }
    function preview() {
        if (!catalog || !selectedRoom) return;
        const data = Object.fromEntries(new FormData(form));
        one('.confirmation p').textContent = [hotel.selectedOptions[0].text,selectedRoom,
            data.arrival+' – '+data.departure,one('#nights').textContent,'객실 '+data.room,
            '성인 '+data.adult,'어린이 '+data.child,data.promo].filter(Boolean).join(' · ');
        confirmation.hidden = false;
        confirmation.scrollIntoView({block:'center'});
    }
    function validate() {
        updateDates();
        if (!hotel.reportValidity()) return false;
        if (!arrival.validity.valid || !departure.validity.valid) {
            toggleCalendar(true);
            form.reportValidity();
            return false;
        }
        toggleCalendar(false);
        return form.reportValidity();
    }
    updateDates();
    openMonth(arrival.value);
    dateLabel();
    filterRooms();
    form.onsubmit = e => {
        e.preventDefault();
        if (!validate()) return;
        if (!catalog) {
            try {
                sessionStorage.setItem(pendingKey,JSON.stringify(Object.fromEntries(new FormData(form))));
                bookingURL.searchParams.set('search','1');
            } catch {
                for (const [name,value] of new FormData(form)) if (name!=='promo') bookingURL.searchParams.set(name,value);
            }
            location.assign(bookingURL);
        } else if (selectedRoom) preview();
        else catalog.querySelector('article:not([hidden])').scrollIntoView({block:'center'});
    };
    if (!catalog) return;
    const note = catalog.querySelector('[role=status]');
    function resetChoice() {
        selectedRoom = '';
        confirmation.hidden = true;
        note.textContent = '체험 예약은 이 브라우저에만 저장됩니다. 실제 예약 문의 064-780-8000';
        filterRooms();
    }
    hotel.onchange = resetChoice;
    form.oninput = () => confirmation.hidden = true;
    trigger.addEventListener('click', () => confirmation.hidden = true);
    all('.room-catalog article [data-book]').forEach(btn => {
        btn.onclick = () => {
            hotel.selectedIndex = Number(btn.dataset.book);
            selectedRoom = btn.dataset.unit || '유형 미지정';
            filterRooms();
            note.textContent = hotel.selectedOptions[0].text + ' · ' + selectedRoom + ' 선택';
            if (validate()) preview();
        };
    });
    all('.room-catalog nav a').forEach((link,i) => link.onclick = () => {
        hotel.selectedIndex = i+1;
        resetChoice();
    });
    if (selectedRoom) {
        const matched = all('.room-catalog article [data-book]').find(b => Number(b.dataset.book)===hotel.selectedIndex && b.dataset.unit===selectedRoom);
        if (matched) note.textContent = hotel.selectedOptions[0].text+' · '+selectedRoom+' 선택';
        else selectedRoom = '';
    }
    one('.change').onclick = () => { resetChoice(); trigger.focus(); };
    one('.save').onclick = () => {
        if (!selectedRoom || !validate()) return;
        const key = 'haevichi.demo.reservations';
        try {
            const entries = JSON.parse(localStorage.getItem(key) || '[]');
            const data = Object.fromEntries(new FormData(form));
            data.unit = selectedRoom;
            data.id = crypto.getRandomValues(new Uint32Array(4)).join('-');
            localStorage.setItem(key, JSON.stringify([data,...entries]));
        } catch {
            note.textContent = '예약을 저장할 수 없습니다. 브라우저 저장 설정을 확인해 주세요.';
            return;
        }
        one('.save').disabled = true;
        location.replace('reservations.html#bookings');
    };
}

function updateHeader() {
    document.body.classList.toggle('scrolled', window.scrollY > 0);
}
updateHeader();
window.addEventListener('scroll', updateHeader, { passive:true });
window.addEventListener('pageshow', updateHeader);
