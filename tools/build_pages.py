"""Run python tools/build_pages.py to refresh static HTML after editing index or page data."""
from pathlib import Path
from html import escape
import re

root = Path(__file__).resolve().parents[1]
home = (root / 'index.html').read_text(encoding='utf8')
pages = {}
hero = 'Hero/hero1.png'


def add(key, title, intro, photo=hero, parent='', action=''):
    assert (root / 'images' / photo).is_file(), photo
    pages[key] = dict(title=title, intro=intro, photo=photo, parent=parent, action=action)


def link(key, label):
    return f'<a href="{key}.html">{escape(label)}</a>'


def contact(address, label):
    return f'<a href="{address}">{escape(label)}</a>'


add('rooms', '객실 전체보기', '호텔과 리조트의 공간 구성을 비교하고 여행에 맞는 객실을 찾아보세요.')
for kind, name, intro, cover in [
    ('hotel', '호텔', '표선 앞바다를 마주한 호텔에서 온돌 객실부터 독립된 거실을 갖춘 스위트까지 살펴보세요.', 'Hotel 01.png'),
    ('resort', '리조트', '제주의 돌과 바람, 노을에서 영감을 받은 공간과 여럿이 머물기 좋은 스위트를 소개합니다.', 'Resort03.png')
]:
    add(kind+'-rooms', name, intro, 'Room Image/'+cover, 'rooms')

room_groups = {
    'hotel-standard': ('스탠다드', [
        ('superior','수페리어','47㎡의 공간을 실용적으로 구성한 호텔의 기본 객실입니다.'),
        ('deluxe','디럭스','호텔 고층의 창가에서 제주의 바다가 옆으로 펼쳐집니다.'),
        ('executive','이그제큐티브','침실에서 정면으로 바다를 바라보며 아침을 맞이할 수 있습니다.'),
        ('ondol','온돌','따뜻한 온돌방과 마루로 구성된 좌식 객실입니다.')]),
    'hotel-suite': ('스위트', [
        ('ocean-suite','오션 스위트','욕조에서도 표선 앞바다가 보입니다. 창가에서 바다의 빛이 바뀌는 모습을 감상해 보세요.'),
        ('family-suite','패밀리 스위트','침실 두 곳 사이에 넓은 거실이 있어 가족과 함께하는 시간과 개인 휴식을 나누기 좋습니다.'),
        ('king-suite','킹 스위트','93㎡의 객실에 침실과 거실이 분리되어 있어 잠자리와 생활 공간을 따로 사용할 수 있습니다.'),
        ('ondolsuite','온돌 스위트','온돌방 두 곳을 갖춘 객실로 바닥에서 생활하는 어린아이와 함께 머물기 좋습니다.')]),
    'hotel-premium': ('프리미엄 스위트', [
        ('haevichi-suite','해비치 / 로얄 스위트','호텔 최상층에서 제주 해안의 전경을 한눈에 담아 보세요.'),
        ('presidential-suite','프레지덴셜 스위트','별도 집무실을 갖춘 호텔의 하나뿐인 스위트입니다. 휴식 공간과 업무 공간이 구분됩니다.')]),
    'hotel-special': ('특별객실', [('honors-g-space','아너스지 스페이스','제네시스의 디자인을 담은 전용 객실입니다. 이용 자격과 예약 절차는 객실 예약실에 문의해 주세요.')]),
    'resort-suite': ('스위트', [
        ('junior-suite','주니어 스위트','거실과 침실을 나누어 일행의 휴식을 방해하지 않고 시간을 보낼 수 있는 기본 스위트입니다.'),
        ('ocean-suite','오션 스위트','탁 트인 바다 전망과 두 개의 침실, 여유로운 거실을 갖춘 리조트 스위트입니다.'),
        ('palm-suite','팜 스위트','198㎡의 공간에 거실과 다이닝, 게스트룸과 운동 공간까지 마련되어 있습니다.')]),
    'resort-premium': ('프리미엄 스위트', [
        ('junior-suite-terrace','주니어 스위트 테라스','야외 테라스에 나서면 객실 바로 앞에서 바닷바람을 느낄 수 있습니다.'),
        ('classic-suite','클래식 스위트','더블 침실 두 곳 또는 온돌방 두 곳으로 구성된 타입 중 잠자리 취향에 맞춰 선택하세요.'),
        ('grand-suite','그랜드 스위트','더블 침실과 온돌방을 함께 갖춰 여러 세대가 여행하기 좋습니다. 통창으로 제주 풍경을 감상할 수 있습니다.')]),
    'resort-signature': ('시그니처 스위트', [
        ('signature-dol-suite','시그니처 돌 스위트','제주의 돌에서 영감을 얻은 스튜디오형 객실로 거실과 침실이 한 공간으로 이어집니다.'),
        ('signature-baram-suite','시그니처 바람 스위트','거실과 침실 사이의 미닫이문으로 공간을 나눌 수 있습니다. 게스트룸과 타원형 욕조도 갖추었습니다.'),
        ('signature-noeul-suite','시그니처 노을 스위트','통창 앞에 놓인 원형 욕조에서 저녁 하늘의 빛을 감상할 수 있는 스위트입니다.')]),
    'resort-special': ('특별객실', [('master-suite','마스터 스위트','넓은 통창을 따라 제주 풍경이 이어집니다. 거실과 다이닝 공간에서 함께 식사하고 대화를 나누기 좋습니다.')])
}
for group, (label, rooms) in room_groups.items():
    kind = group.split('-')[0]
    parent = kind+'-rooms'
    photos = ['Hotel 01.png','Hotel 02.png','Hotel 03.png','Hotel 04.png'] if kind=='hotel' else ['Resort03.png','Resort04.jpg']
    add(group, label, ' · '.join(row[1] for row in rooms), pages[parent]['photo'], parent)
    for i, (slug,title,summary) in enumerate(rooms):
        add(parent+'-'+slug, title, summary, 'Room Image/'+photos[i % len(photos)], group)

add('offers','스페셜 오퍼','객실과 수영장을 함께 즐기는 패키지부터 오후의 티 세트까지, 여행에 어울리는 혜택을 찾아보세요.', 'Offer Image/Hotel 1.png')
add('offers-package-hotel','객실 패키지','수영을 즐기는 호텔 여행과 조식을 선택할 수 있는 리조트 여행을 비교해 보세요.', 'Offer Image/Resort 1.png','offers')
add('offers-dining','다이닝 프로모션','제주의 과일과 디저트를 곁들인 오후의 티타임을 소개합니다.', 'Offer Image/Dining 2.png','offers')
add('stay-pool','Stay Cool, Stay Pool','호텔 숙박과 수영장 무제한 이용, 테이크아웃 위트비어 생맥주 두 잔이 포함된 구성입니다.', 'facility1/facility_fitness1.png','offers-package-hotel')
add('essential-stay','Essential Stay','리조트 객실에 아메리카노 두 잔이 포함됩니다. 객실 단독 또는 조식 포함 구성을 선택할 수 있습니다.', 'Offer Image/Resort 2.png','offers-package-hotel')
add('tea-set','Afternoon Tea Set','제주 애플망고와 여섯 가지 디저트를 차와 함께 즐기는 세트입니다.', 'Offer Image/Dining 2.png','offers-dining')

add('dining','다이닝','제주 식재료로 차려낸 한 끼부터 저녁의 라이브 연주까지, 취향에 맞는 장소를 찾아보세요.','Dining Image/restaurant1.png')
add('facilities','부대시설','바다를 마주한 수영장과 스파, 가족을 위한 놀이 공간을 둘러보세요.','facility1/facility_fitness1.png')
add('concierge','컨시어지','도착부터 출발까지 필요한 대여와 보관 서비스를 안내합니다.','Hero/hero2.png')
for key, name, intro, photo in [
    ('dining-restaurant','레스토랑','프렌치, 한식, 일식, 중식과 이탈리안 요리를 만나보세요.','Dining Image/restaurant5.png'),
    ('dining-bar','바','라이브 음악에 어울리는 칵테일과 와인을 골라보세요.','Dining Image/bar.png'),
    ('dining-bakery','베이커리','갓 구운 빵과 음료로 가볍게 하루를 시작하세요.','Dining Image/bakery.png'),
    ('facilities-fitness','스파 & 피트니스','물놀이와 운동, 몸을 풀어주는 스파를 한곳에서 살펴보세요.','facility3/facility_fitness3.png'),
    ('facilities-convenience','편의시설','여행용품 구입부터 문서 작업까지 필요한 장소를 안내합니다.','facility_Convenience1.png'),
    ('facilities-kids','키즈시설','활동적인 놀이와 실내 게임을 연령과 취향에 따라 선택하세요.','facility_kids2.png')]:
    add(key,name,intro,photo,key.split('-')[0])

# Keep the card photographs and descriptions in sync with the home page.
for item in re.findall(r'<li\b[^>]*>(.*?)</li>',home,re.S):
    match = re.search(r'<h3>(.*?)</h3>\s*<p[^>]*>(.*?)</p>.*?href="./pages/([^"]+).html"',item,re.S)
    if not match: continue
    title, intro, key = match.groups()
    if not key.startswith(('dining-', 'facilities-')) and key not in ('bike','happy-service','luggage'): continue
    img = re.search(r'src="./images/([^"]+)"',item)
    parent = next((k for k in reversed(pages) if key.startswith(k+'-')), 'concierge')
    intro = ' '.join(re.sub('<[^>]*>', ' ',intro).split()).rstrip('. ')+'.'
    add(key,title,intro,img[1] if img else 'Hero/hero3.png',parent)
for slug,title,intro,img in [
    ('outdoor-pool','트윈 풀 (실외)','바닷바람을 맞으며 수영할 수 있는 야외 온수 풀입니다. 방문 전 기상 상황에 따른 운영 여부를 확인해 주세요.','facility1/facility_fitness1.png'),
    ('sauna','사우나','천연 암반수를 이용한 온탕에서 여행으로 지친 몸을 풀어 보세요.','facility3/facility_fitness3.png'),
    ('gym','피트니스 센터','트레이닝 기구를 이용한 운동과 요가 프로그램을 즐길 수 있습니다. 운동복과 실내 운동화를 준비해 주세요.','Offer Image/Wellness 1.png')]:
    add('facilities-fitness-'+slug,title,intro,img,'facilities-fitness')

add('meeting','웨딩 · 비즈니스','예식부터 기업 행사까지, 초대할 인원과 행사 형식에 맞는 공간을 선택하세요.','Hero/hero3.png')
sales = contact('mailto:sales@haevichi.com','행사 문의 메일 보내기') + contact('tel:02-6370-1954','02-6370-1954')
for slug,title,intro in [
    ('indoor','실내 웨딩','날씨와 관계없이 연회장에서 예식과 식사를 이어갈 수 있습니다. 예식일과 하객 수에 맞춰 좌석 배치를 상담하세요.'),
    ('outdoor','실외 웨딩','제주의 바다와 야자수를 배경으로 야외 예식을 준비해 보세요. 우천 시 대체 장소를 함께 문의하세요.'),
    ('grand-ballroom','그랜드볼룸','천 명 이상이 모이는 대규모 행사에 어울리는 공간입니다. 무대, 식사와 좌석 배치에 따라 수용 인원이 달라집니다.'),
    ('crystal-hall','크리스탈홀','호텔과 리조트 사이 지하 1층에 자리해 두 곳의 투숙객이 함께 참석하는 행사에 편리합니다.'),
    ('small-meeting-room','소규모 연회장','열 명 안팎의 참석자가 한자리에 모이는 회의나 소규모 미팅에 적합합니다.'),
    ('outdoor-catering','케이터링','잔디 정원이나 수영장을 활용하는 야외 연회입니다. 희망 장소와 식사 구성을 알려주세요.'),
    ('inquiry','상담 문의','행사 날짜와 시간, 참석 인원, 식사 여부, 필요한 음향 및 영상 장비를 알려주시면 상담에 도움이 됩니다.')]:
    add('meeting-'+slug,title,intro,'Hero/hero4.png','meeting',sales)

add('membership','멤버십','제주와 롤링힐스에서 이용할 수 있는 숙박과 식사 혜택을 살펴보세요.',hero,'',link('hub-ko-join-select','가입하기'))
for slug,title,photo,desc in [
    ('haevichi','해비치 멤버십','Haevichi','제주 객실 숙박과 조식, 주중 객실 30% 할인 · 시안 예시 금액 KRW 500,000'),
    ('rollinghills-ko-membership','롤링힐스 멤버십','Rollinghills','블루 사파이어와 더 키친에서 즐기는 다이닝 멤버십 · 시안 예시 금액 KRW 420,000')]:
    add(slug,title,desc,'Membership/'+photo+'.png','membership',link('hub-ko-join-select','가입하기')+contact('mailto:membership@haevichi.com','멤버십 문의'))

add('corp-ko-ourstory-aboutus','해비치 소개','해가 처음 비추는 곳이라는 이름을 가진 해비치는 제주 표선 해안에 자리합니다. 호텔과 리조트, 다이닝과 산책을 한자리에서 즐겨보세요.',hero,'',link('location','오시는 길'))
add('location','오시는 길','제주특별자치도 서귀포시 표선면 민속해안로 537 · 내비게이션에서 해비치 호텔앤드리조트 제주를 검색하세요.','Hero/hero2.png','',contact('tel:064-780-8100','대표번호 064-780-8100'))
add('jeju-en','Haevichi Hotel & Resort Jeju','537 Minsokhaean-ro, Pyoseon-myeon, Seogwipo-si, Jeju. For room enquiries, contact our reservations team.',hero,'',contact('mailto:rsvn@haevichi.com','Room enquiries')+link('rooms','Rooms · KR'))
for slug,title,desc in [
    ('rollinghills','롤링힐스 호텔','경기도 화성에서 가족과 함께 정원을 산책하며 쉬어 갈 수 있는 호텔입니다.'),
    ('ccjeju','해비치 컨트리클럽 제주','제주의 자연 속에서 라운드를 즐기는 골프 여행을 계획해 보세요.'),
    ('ccseoul','해비치 컨트리클럽 서울','경기도 남양주에 있는 해비치 골프장의 코스와 이용 방법을 확인하세요.')]:
    add(slug+'-ko',title,desc,hero,'',contact('https://www.haevichi.com/'+slug+'/ko/','공식 사이트 방문'))

book = '<button data-book>예약 조건 선택</button>'
history = '<a href="reservations.html#bookings">예약조회</a>'
support = contact('tel:064-780-8100','대표번호 064-780-8100')+contact('mailto:info@haevichi.com','이메일 문의')
add('support','고객센터','객실 예약은 064-780-8000, 행사 상담은 02-6370-1954, 멤버십 문의는 02-6370-1945로 연락해 주세요.',hero,'',support)
add('floor','Floor Guide','호텔과 리조트 사이 지하 1층에는 크리스탈홀이 있습니다. 다른 시설로 이동할 때는 현재 계신 건물과 목적지를 컨시어지에 알려주세요.',hero,'concierge',support)
add('contacts','Contacts','객실 예약과 단체 행사에 대한 문의처입니다. 일반 서비스는 대표번호 064-780-8100으로 문의하세요.',hero,'concierge',contact('mailto:rsvn@haevichi.com','객실 예약')+sales)
add('hub-ko-login','로그인','시연용 화면입니다. 실제 아이디나 비밀번호 없이 마이페이지를 체험할 수 있습니다.',hero,'',link('mypage','체험 로그인')+link('hub-ko-join-select','회원가입')+link('find','아이디 · 비밀번호 찾기'))
add('hub-ko-join-select','회원가입','예약 내역과 멤버십 혜택을 한곳에서 확인하세요. 체험 과정에서는 개인정보를 수집하거나 실제 계정을 만들지 않습니다.',hero,'',link('join-info','가입 방법 보기')+link('mypage','마이페이지 체험'))
add('join-info','회원가입 · 간편 가입 안내','실제 회원 가입은 공식 회원가입 화면에서 본인 확인과 약관 동의를 거쳐 진행해 주세요.',hero,'',contact('https://www.haevichi.com/hub/ko/join-select','공식 회원가입')+link('hub-ko-login','로그인'))
add('find','아이디 · 비밀번호 찾기','실제 계정은 공식 로그인 화면에서 아이디 또는 비밀번호 찾기를 선택하고 본인 확인을 진행하세요.',hero,'',contact('https://www.haevichi.com/hub/ko/login','공식 로그인')+link('support','고객센터'))
add('mypage','마이페이지','이 브라우저에서 저장한 체험 예약을 관리하고 멤버십 안내를 확인하세요.',hero,'',history+link('../index','홈으로'))
for slug,title,desc,action in [
    ('reservations','예약 내역','이 브라우저에 저장한 체험 예약을 조회하거나 취소할 수 있습니다.',history+book),
    ('benefits','멤버십 혜택','해비치와 롤링힐스 멤버십의 숙박 및 식사 혜택을 비교하세요.',link('membership','멤버십 보기')),
    ('help','고객센터','예약 변경이나 시설 이용에 관해 궁금한 내용을 문의해 주세요.',link('support','연락처 보기'))]:
    add(slug,title,desc,hero,'mypage',action)
add('lookup','예약조회','체험 예약은 저장한 브라우저에서만 확인할 수 있습니다. 실제 예약은 객실 예약실로 문의하세요.',hero,'',history+contact('tel:064-780-8000','예약실 전화'))
add('terms','해비치약관','이 사이트는 체험용입니다. 예약 저장이나 회원가입 체험으로 계약이나 결제가 이루어지지 않습니다.',hero,'',contact('https://www.haevichi.com/hub/ko/common/policy/20000','공식 이용약관'))
add('privacy','개인정보처리방침','체험 예약의 날짜, 인원, 숙소, 프로모션 코드는 브라우저에 저장됩니다. 예약조회에서 취소하거나 사이트 데이터를 삭제해 지울 수 있습니다.',hero,'',history+contact('https://www.haevichi.com/hub/ko/common/privacy/20000','공식 개인정보처리방침'))
add('email-policy','이메일무단수집금지','사이트에 안내된 이메일은 고객 문의를 위한 주소입니다. 자동 수집이나 광고 발송에 사용하지 마세요.',hero,'',link('support','고객센터'))
add('sitemap','전체 메뉴','카테고리를 선택해 세부 정보를 확인하세요.',hero,'',link('guide','세부 안내'))
add('guide','전체 메뉴 · 세부 안내','숙소와 객실 종류, 식당, 부대시설, 이용 안내를 항목별로 찾을 수 있습니다.')
add('availability','객실 목록','시연용 객실입니다. 실제 잔여 수량과 요금은 객실 예약실에서 확인해 주세요.',hero,'',book+link('empty','객실 없음 예시'))
add('empty','선택한 조건에 객실이 없습니다','객실이 없는 경우의 시연 화면입니다. 날짜 또는 인원을 바꾸어 다시 확인하세요.',hero,'',book+link('availability','객실 목록'))

add('offers-resort','리조트 패키지','리조트 숙박과 함께 즐길 수 있는 수영장과 조식 구성을 살펴보세요.','Offer Image/Resort 1.png','offers')
pages['essential-stay'].update(parent='offers-resort',photo='Offer Image/Resort 2.png')
pages['stay-pool']['photo']='Offer Image/Hotel 1.png'
pages['tea-set']['photo']='Offer Image/Dining 1.png'
add('hotel-essential','Essential Stay · 호텔','숙박 위주로 여행하거나 아침 식사를 함께 즐기고 싶을 때 선택하는 호텔 패키지입니다.','Offer Image/Hotel 2.png','offers-package-hotel')
add('resort-pool','Stay Cool, Stay Pool · 리조트','리조트 숙박과 함께 제주 바다를 마주한 야외 수영장에서 여름을 즐겨 보세요.','Offer Image/Resort 1.png','offers-resort')
add('drinks','여름 한정 칵테일','바99에서 제주의 여름을 담은 칵테일을 즐겨 보세요. 주류는 성인만 이용할 수 있습니다.','Offer Image/Dining 2.png','offers-dining',link('dining-bar-bar-99','바99 보기'))
add('mango','제주 애플망고 빙수','제주 애플망고를 올린 계절 빙수입니다. 과일 수급에 따라 판매 기간이 달라질 수 있습니다.','Offer Image/Dining 3.png','offers-dining',link('dining-bakery-margaux','마고 보기'))
add('dessert','애플망고 밀크티','달콤한 망고와 부드러운 밀크티를 곁들이는 오후의 디저트 구성입니다.','Offer Image/Dining 4.png','offers-dining')
add('events','이벤트','계절별 행사와 제휴 혜택을 확인하세요.','Offer Image/Event 1.png','offers')
add('summer','Hello Summer','물놀이를 계획하고 있다면 실내외 수영장의 운영 상황을 먼저 확인해 주세요.','Offer Image/Event 1.png','events',link('facilities-fitness','수영장 안내'))
add('store','해비치 샵','제주에서의 시간을 기억할 소품과 선물을 둘러보세요.','Offer Image/Event 2.png','events',link('facilities-convenience-marie','마리 안내'))
add('benefit-event','제휴 혜택','제휴 카드별 적용 대상과 중복 할인 가능 여부는 결제 전 고객센터에서 확인해 주세요.','Membership/Haevichi.png','events')
add('wellness','웰니스','일상에서 벗어나 몸과 마음을 돌보는 시간을 가져 보세요.','Offer Image/Wellness 1.png','offers')
add('wellness-program','웰니스 프로그램','가벼운 스트레칭과 호흡으로 하루를 시작해 보세요. 프로그램 일정과 준비물은 피트니스 센터에 문의하세요.','Offer Image/Wellness 1.png','wellness',link('facilities-fitness-gym','피트니스 센터'))

# The numbered photographs follow the row order in Figma's 02-최종 시안.
banners = {
    'hotel-rooms': ('Hotel','0-0'), 'resort-rooms': ('Resort','1-0'),
    'offers': ('Special Offers','2-8'), 'dining': ('Dining','3-0'),
    'facilities': ('Facility','4-0'), 'meeting': ('Wedding & Business','5-0'),
    'concierge': ('Concierge','6-0'), 'membership': ('Membership','7-0')
}
for key, (_, asset) in banners.items():
    pages[key]['photo'] = 'sub/'+asset+'.png'
for i, kind in enumerate(['hotel','resort']):
    for j, k in enumerate([k for k in pages if k.startswith(kind+'-rooms-')],1):
        pages[k]['photo'] = f'sub/{i}-{j}.png'
# The middle pair appears in a different order in the hotel design.
pages['hotel-rooms-family-suite']['photo'] = 'sub/0-7.png'
pages['hotel-rooms-king-suite']['photo'] = 'sub/0-6.png'
for key,asset in zip(['meeting-indoor','meeting-outdoor','meeting-grand-ballroom','meeting-crystal-hall',
                      'facilities-fitness-outdoor-pool','facilities-fitness-sauna','facilities-fitness-gym'],
                     ['5-1','5-2','5-3','5-4','4-3','4-5','4-6']):
    pages[key]['photo'] = 'sub/'+asset+'.png'


def children(parent):
    return [k for k,v in pages.items() if v['parent']==parent]


def cards(keys, compact=False):
    html = ''
    for k in keys:
        d = pages[k]
        img = '' if compact else f'<img loading="lazy" src="../images/{d["photo"]}" alt="">'
        html += f'<a class="tile" href="{k}.html">{img}<h3>{escape(d["title"])}</h3><p>{escape(d["intro"])}</p></a>\n'
    return '<div class="tiles">'+html+'</div>'


def band(title, text, content):
    return f'<div class="band"><div class="sheet"><h2>{escape(title)}</h2><p>{escape(text)}</p>{content}</div></div>\n'


def tab_content(label, items):
    buttons = ''
    panels = ''
    for i, (title, body) in enumerate(items):
        buttons += f'<li><button type="button">{escape(title)}</button></li>'
        panels += '<div' + (' hidden' if i else '') + '>' + body + '</div>'
    return (f'<section class="detail-tabs sheet"><ul aria-label="{label}" class="tab-menu">{buttons}</ul>'
            f'<div class="detail-panels">{panels}</div></section>')


# Room facts are deliberately specific to each category; no inferred occupancy or rates.
facts = {
    'hotel': [
        ('47㎡','기본형 객실'), ('고층','측면 바다 전망'), ('정면 바다 전망','바다를 향한 침실'),
        ('온돌방','마루'), ('바다 전망','전망 욕조'), ('침실 2개','거실'),
        ('93㎡','거실 · 침실 분리'), ('온돌방 2개','좌식 생활'), ('최상층','해안 전망'),
        ('독립 집무실','전용 스위트'), ('제네시스 전용','예약 자격 확인')],
    'resort': [
        ('침실','독립 거실'), ('침실 2개','바다 전망'), ('198㎡','별도 운동 공간'),
        ('야외 테라스','바다 전망'), ('더블룸 또는 온돌','침실 2개'), ('더블 침실','온돌방'),
        ('스튜디오형','거실 · 침실 연결'), ('게스트룸','타원형 욕조'), ('통창','원형 욕조'),
        ('파노라마 전망','다이닝 공간')]
}
room_specs = {}
for kind, rows in facts.items():
    keys = [room for group_id in children(kind+'-rooms') for room in children(group_id)]
    room_specs.update(zip(keys, rows, strict=True))


def room_info(key):
    group = pages[key]['parent']
    first,second = room_specs[key]
    items = [('Room/Bed',pages[group]['title']),('Room/Size',first),('Icon_pin.png',second)]
    if key in ('hotel-rooms-ocean-suite','hotel-rooms-family-suite','resort-rooms-signature-dol-suite','resort-rooms-ocean-suite'):
        items.extend([('Room/Shower','레인 샤워'),('TV/Bed','스마트 TV'),('Room/Bar','미니바')])
    items.extend([('Icon-call.png','<a href="tel:064-780-8000">예약 문의</a>'),
                  ('Icon-env.png','<a href="mailto:rsvn@haevichi.com">이메일 문의</a>'),
                  ('hotel.svg',link('facilities','부대시설'))])
    result = '<ul class="room-specs" aria-label="객실 상세 정보">'
    for icon,label in items:
        src = icon + '/24.png' if '/' in icon else icon
        result += f'<li><img src="../images/Icon/{src}" alt="">{label}</li>'
    return result+'</ul>'


def render(key):
    d = pages[key]
    parent = d['parent']
    trail = []
    while parent:
        trail.insert(0,parent)
        parent = pages[parent]['parent']
    group = next((k for k in trail+[key] if k in banners),None)
    title = banners[key][0] if key in banners else d['title']
    stay = {'hotel-rooms':'1','resort-rooms':'2'}.get(group,'')
    is_room = bool(stay and d['parent'] in room_groups)
    unit = d['title'] if is_room else ''
    lead = link('../index','홈')+''.join(link(k,pages[k]['title']) for k in trail)
    collection = key in banners or key == 'rooms'
    editorial = group or key in ('location','corp-ko-ourstory-aboutus','jeju-en','rollinghills-ko','ccjeju-ko','ccseoul-ko')
    layout = 'collection' if collection else 'detail' if editorial else 'service'
    content = ''
    quick_links = ''
    actions = d['action']
    if key=='hub-ko-login':
        actions = '<div class="demo-fields"><label>이메일 또는 아이디<input disabled placeholder="체험 계정"></label><label>비밀번호<input disabled placeholder="입력 없이 체험 가능"></label></div>'+actions
    if stay or key in ['rooms','stay-pool','essential-stay','hotel-essential','resort-pool']:
        actions += book + link('availability','객실 목록 보기') + link('rooms','호텔 · 리조트 비교')
    elif group=='dining' or group=='facilities' or (not actions and group=='concierge'):
        actions += support
    elif group=='offers':
        actions += link('support','이용 문의')
    if key in ['stay-pool','essential-stay','tea-set']:
        actions = '<span>시안 기준 2026.07.01 – 2026.12.31 · 실제 판매 여부는 문의해 주세요.</span>'+actions
    controls = '<div class="actions">'+actions+'</div>' if actions else ''
    if key in ['hotel-rooms','resort-rooms','dining','facilities','offers','meeting']:
        sections = []
        if stay:
            names = ['Standard Rooms','Suite Rooms','Premium Suite Rooms','Special Suite Room'] if stay=='1' else ['Standard Suites','Premium Suites','Signature Suites','Special Suite']
            sections = [(name,pages[k]['intro'],children(k)) for k,name in zip(children(key),names)]
        elif key=='offers':
            sections = [(name, pages[slug]['intro'], children(slug)) for name,slug in [
                ('Hotel Package','offers-package-hotel'),('Resort Package','offers-resort'),
                ('Dining','offers-dining'),('Event','events'),('Wellness','wellness')]]
        elif key=='meeting':
            sections = [('Wedding','제주의 자연을 배경으로 특별한 날을 준비해 보세요.',children(key)[:2]),('Business',d['intro'],children(key)[2:])]
        elif key=='dining':
            sections = [('Bakery & Bar','갓 구운 빵과 음료, 라이브 음악을 만나보세요.',children('dining-bakery')+children('dining-bar')),('Dining',d['intro'],children('dining-restaurant'))]
        else:
            for k in children(key):
                sections.append((pages[k]['title'],pages[k]['intro'],children(k) or [k]))
        quick_links = ''.join(f'<a href="#part-{i}">{escape(name)}</a>' for i,(name,_,_) in enumerate(sections))
        for i,(name,intro,items) in enumerate(sections):
            content += f'<div class="band" id="part-{i}"><div class="sheet"><h2>{escape(name)}</h2>{cards(items)}</div></div>'
        content += '<div class="sheet last">'+controls+'</div>'
    elif key in ['sitemap','guide']:
        keys = list(banners)+['rooms','availability','hub-ko-login','hub-ko-join-select','mypage','lookup','support','location','jeju-en']
        if key=='guide': keys=[k for k in pages if k not in ['guide','sitemap']]
        content += band(title,d['intro'],controls+'<div class="directory">'+''.join(link(k,pages[k]['title']) for k in keys)+'</div>')
    elif key=='membership':
        content += band('Membership',d['intro'],cards(children(key))+controls)
    elif key=='rooms':
        content += tab_content('숙소 선택', [
            (label, link(k, pages[k]['title']+' 전체보기')+cards([room for group_id in children(k) for room in children(group_id)]))
            for label,k in [('Hotel','hotel-rooms'),('Resort','resort-rooms')]])
    elif key=='concierge':
        content += tab_content('컨시어지 안내', [
            ('Service',cards(['happy-service','luggage','bike'],True)),
            ('Contacts',band('연락처',pages['contacts']['intro'], '<div class="actions">'+pages['contacts']['action']+link('contacts','문의처')+support+'</div>')),
            ('Floor Guide',band('층별 안내',pages['floor']['intro'],'<div class="actions">'+link('floor','안내 보기')+'</div>'))])
    elif key=='availability':
        content += '<div class="room-catalog"><h1>객실 예약</h1>'
        content += home[home.index('<form class="reservation-wrap'):home.index('</form>',home.index('<form class="reservation-wrap'))+7]
        content += '<p role="status">체험 예약은 이 브라우저에만 저장됩니다. 실제 예약 문의 064-780-8000</p><div class="confirmation" hidden><h2>예약 내용 확인</h2><p></p><button class="change">조건 수정</button><button class="save">체험 예약 저장</button></div>'
        content += '<nav><a href="#hotel">해비치 호텔 제주</a><a href="#resort">해비치 리조트 제주</a></nav>'
        for number, kind in enumerate(['hotel','resort'], 1):
            content += f'<h2 id="{kind}">해비치 {pages[kind+"-rooms"]["title"]} 제주</h2>'
            for category in children(kind+'-rooms'):
                for room in children(category):
                    row = pages[room]
                    name = escape(row['title'])
                    content += (f'<article><a href="{room}.html"><img loading="lazy" src="../images/{row["photo"]}" alt="{name}"></a>'
                                f'<div><small>{pages[category]["title"]}</small><h3>{name}</h3><p>{escape(row["intro"])}</p>'
                                f'{link(room,"객실 상세보기")}</div><button data-book="{number}" data-unit="{name}">객실 선택</button></article>')
        content += '<article><div><h3>롤링힐스 호텔</h3><p>객실 유형은 별도 문의해 주세요.</p></div><button data-book="3">객실 선택</button></article></div>'
    else:
        related = children(key)
        if not related and d['parent']:
            related=[k for k in children(d['parent']) if k!=key][:2]
        if is_room:
            content += (f'<div class="room-overview"><div class="copy"><nav class="crumbs">{lead}</nav>'
                        f'<h1>{escape(title)}</h1><p>{escape(d["intro"])}</p>{controls}</div>{room_info(key)}</div>')
        elif layout == 'detail':
            content += f'<div class="copy"><nav class="crumbs">{lead}</nav><h1>{escape(title)}</h1><p>{escape(d["intro"])}</p>{controls}</div>'
        else:
            content += band(d['title'],d['intro'],controls)
        if key=='location':
            content += ('<iframe class="location-map" loading="lazy" title="카카오맵 · 해비치 호텔앤드리조트 제주" '
                        'src="https://map.kakao.com/link/map/해비치호텔앤드리조트 제주,33.3214528,126.8446188"></iframe>')
        if related:
            content += band(pages[d['parent']]['title'] if not children(key) else '목록','',cards(related,key in ['mypage','concierge']))
    photo = d['photo']
    if key in room_groups:
        photo = pages[children(key)[0]]['photo']
    if key in ('haevichi','rollinghills-ko-membership'):
        photo = pages['membership']['photo']
    if key in ('essential-stay','resort-pool'): stay='2'
    if key in ('stay-pool','hotel-essential'): stay='1'
    body = f'''<body class="subpage {layout}" data-stay="{stay}" data-unit="{escape(unit)}">'''
    banner = ''
    if collection:
        if not quick_links:
            quick_links = '<a href="#collection">'+escape(d['title'])+' 보기</a>'
        banner = (f'<div class="cover"><img src="../images/{photo}" alt="" fetchpriority="high">'
                  f'<div class="caption"><h1>{escape(title)}</h1><nav>{quick_links}</nav></div></div>')
        content = '<div id="collection" class="inner">'+content+'</div>'
    elif layout == 'detail':
        banner = f'<div class="photograph"><img src="../images/{photo}" alt="{escape(title)}"></div>'
    else:
        content = content.replace('<h2>', '<h1>', 1).replace('</h2>', '</h1>', 1)
    main = '<main id="main" class="inner">' if layout != 'collection' else '<main id="main">'
    page_head = head
    if key == 'mypage' or d['parent'] == 'mypage':
        page_head = head.replace('</head>', '    <link rel="stylesheet" href="../css/account.css?v=stay3">\n</head>')
        body = '<body class="subpage account-page">'
        content = (root/'tools/account.html').read_text(encoding='utf8')
        for panel, owner in [('bookings','reservations'), ('assistance','help')]:
            if key != owner:
                content = re.sub(r'        <div class="account-panel" id="'+panel+r'">.*?\n        </div>', '', content, flags=re.S)
        content = content.replace('<h1>마이페이지</h1>', '<h1>'+escape(d['title'])+'</h1>')
        content = content.replace(f'href="{key}.html', f'aria-current="page" href="{key}.html')
        content += '<script defer src="../account.js?v=stay3"></script>\n'
    return (page_head.replace('<body>',body).replace('<title>', '<title>'+escape(d['title'])+' | ')
            + main+banner+content+'</main>\n'+tail)


def relative(s):
    return s.replace('./pages/','./').replace('./images/','../images/').replace('./index.html','../index.html').replace('./css/','../css/').replace('./font/','../font/').replace('./interactions.js','../interactions.js')


head = relative(home.split('<main>')[0])
head = re.sub(r' *<link [^>]*https://[^>]*>', '', head)
head = head.replace('</head>', '    <link rel="stylesheet" href="../css/pages.css?v=header5">\n</head>')
tail = relative(home[home.index('<footer>'):home.index('</footer>')+9]+'\n'+home[home.index('<script src="./interactions.js'):])
assert not set(re.findall(r'href="./pages/([^"]+)\.html"',home))-pages.keys()
for key in pages:
    (root/'pages'/f'{key}.html').write_text(render(key).rstrip()+'\n',encoding='utf8')
print(len(pages),'pages')
