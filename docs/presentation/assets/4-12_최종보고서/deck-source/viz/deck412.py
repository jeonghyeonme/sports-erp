# 4-12 최종 보고서 덱 생성기 — 혼자 넘겨 읽는 보고서(중간보고서 4-7과 같은 형식), 30장.
# 구성안: docs/presentation/4-12_최종보고서_슬라이드구성.md. 색·글꼴·머리말·카드는 14주차 deck411.py와 같다(4-0 §4).
# 사용: python3 viz/deck412.py deck-out   → deck-out/project/{deck.json, deck.css, slides/*.html}
# RFP 집계는 요구사항추적표 §3에서 읽고, 부하 숫자는 13주차 data/loadtest.json을 읽는다. 캡처는 새로 찍지 않고 기존 것(아래 IMG)을 쓴다.
import json, os, re, sys, datetime

OUT = sys.argv[1] if len(sys.argv) > 1 else 'deck-out'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
DOTS = open(os.path.join(HERE, '..', '..', '..', '4-11_최종발표', 'deck-source', 'deck-out', 'dots.svg'), encoding='utf-8').read().strip()
LT = json.load(open(os.path.join(HERE, '..', '..', '..', '4-10_13주차발표', 'deck-source', 'data', 'loadtest.json'), encoding='utf-8'))

# ── RFP 판정(요구사항추적표 §3 — 원천) ──
def clauses():
    md = open(os.path.join(ROOT, 'docs', 'reference', '요구사항추적표.md'), encoding='utf-8').read()
    out = []
    for line in md.split('\n'):
        c = [x.strip() for x in line.split('|')[1:-1]]
        if len(c) == 5 and re.match(r'^[FNTPC]\d', c[0]):
            out.append({'id': c[0], 'area': c[1], 'status': c[3]})
    assert len(out) == 72, len(out)
    return out
CL = clauses()
def cnt(s, pred=lambda c: True):
    return sum(1 for c in CL if c['status'] == s and pred(c))
N_DONE, N_ADJ, N_PART, N_EXC, N_NA = cnt('구현'), cnt('조정'), cnt('부분'), cnt('미구현'), cnt('해당 없음')
assert (N_DONE, N_ADJ, N_PART, N_EXC, N_NA) == (52, 7, 0, 3, 10), (N_DONE, N_ADJ, N_PART, N_EXC, N_NA)
DEN = 72 - N_NA - N_EXC

INK, SUB, NAVY, AMBER, GREEN, LINE, LINE2, BG, CARDBG, SOFT = '#14191C', '#4B5563', '#1E3A5F', '#9A5A0C', '#187650', '#E1E4E1', '#CBD0CD', '#F4F5F3', '#FFFFFF', '#EBEEEC'
NAVY_S, AMBER_S, GREEN_S, GRAY, GRAY_S, RED, RED_S = '#E7ECF1', '#FBEEDD', '#E3F3EB', '#5B6470', '#EDEFEE', '#9B2C2C', '#F9E7E5'
BODYF = "'Noto Sans KR', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif"
HEADF = "'Gothic A1', 'Noto Sans KR', 'Malgun Gothic', sans-serif"
MONOF = "'JetBrains Mono', 'Noto Sans KR', Consolas, monospace"
SHADOW = 'box-shadow:0 1px 2px rgba(20,25,28,0.05), 0 14px 32px -18px rgba(20,25,28,0.28)'
CARD = f'display:flex; flex-direction:column; gap:12px; background:{CARDBG}; border:1px solid {LINE}; border-radius:14px; padding:28px 30px; {SHADOW}'

# 업로드한 캡처(아티팩트 자산). 원본 경로와 찍은 날은 구성안 "캡처 출처" 표.
IMG = {
    'biz': '/_blob/0dfaf4fe613e3f51e36c88bea7b7d72a',        # figs/biz.png 2000×1400
    'iso': '/_blob/317933d971cc4ac2099db373e16c1406',        # figs/iso.png
    'rsv': '/_blob/1b1b6f0937891cb517f4fd2b1149f882',        # figs/rsv.png
    'admin': '/_blob/c64c94b63a29a6652650129c851a8064',      # 중 ov-scope-admin.png 2880×1800 (10-22)
    'mHome': '/_blob/3bc4e6312b92646251046a8d4ad8bdad',      # M m-home.png 720×1520 (11-15)
    'hqStaff': '/_blob/7e3554ed464f2b248c62a95df5ab4f5d',    # M hq-staff.png 1440×900
    'report': '/_blob/d79b38f2a36dcf2b886ebba9bb68765b',     # 12 report-top.png 2880×1800
    'baRsv': '/_blob/ea847923f2b4b0f7d013521e369a9a38',      # M ba-reservations.png
    'baAtt': '/_blob/c868729316ea5d1fdc59557d6903735f',      # M ba-attendance.png
    'mPrograms': '/_blob/ba9f965b1d69c6f4043b2b52abcb1277',  # M m-programs.png 720×1520
    'sheetAfter': '/_blob/789d84ce883cda4ed73eeffd003e9398', # 13 member-sheet-after.png 1082×2202
    'homePt': '/_blob/e3e199688cad955e240a1b99ccfa6ab9',     # 13 member-home-pt.png 1082×2202
    'rounds': '/_blob/469031e5a96f9d862685384b4f151b19',     # 10 c-rounds.png 2318×1110
    'perm': '/_blob/bc91c626e930cdbdbf1c6f5956889eae',       # M hq-permissions.png
    'audit': '/_blob/89fbab306b20595cc71c51efd6bcdda7',      # M hq-audit.png
    'sheetBefore': '/_blob/57548cfbb1c58ba3915b2cff4f6a6952',# 13 member-sheet-before.png
    'uxQuick': '/_blob/424d551e44b47af127507b84077f8d6a',    # 11 ux-quick.png 2880×1800
    'chartHq': '/_blob/889f16950aeb890642a75be095ff2306',    # 11 chart-hq.png 2880×1800
    'narrowB': '/_blob/e8b8a17d4dd18f9a8d199f024a59e2c0',    # 12 narrow-reservations-before.png 1600×1800
    'narrowA': '/_blob/aadbe3ef8075dd62524403fa78198485',    # 12 narrow-reservations-after.png 1600×1800
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def label(t, c=NAVY):
    return f'<p style="font-family:{MONOF}; font-size:24px; font-weight:600; letter-spacing:3px; color:{c}">{t}</p>'


def h2(t):
    return f'<h2 style="font-family:{HEADF}; font-size:56px; font-weight:700; line-height:1.15; letter-spacing:-1px; color:{INK}">{t}</h2>'


def h3(t, size=32, color=INK):
    return f'<h3 style="font-family:{HEADF}; font-size:{size}px; font-weight:700; line-height:1.25; color:{color}">{t}</h3>'


def p(t, size=26, color=SUB, extra=''):
    return f'<p style="font-size:{size}px; font-weight:400; line-height:1.45; color:{color}{"; " + extra if extra else ""}">{t}</p>'


def mono(t, size=24, color=NAVY):
    return f'<p style="font-family:{MONOF}; font-size:{size}px; font-weight:600; letter-spacing:1px; color:{color}">{t}</p>'


def pill(t, fg, bg, border=None):
    b = f'; border:1px solid {border}' if border else ''
    return f'<p style="font-size:24px; font-weight:600; color:{fg}; background:{bg}; border-radius:999px; padding:4px 16px; white-space:nowrap{b}">{t}</p>'


def icon(n, c, s=30):
    return f'<x-icon name="{n}" style="color:{c}; width:{s}px; height:{s}px"></x-icon>'


def foot(t):
    return f'<p style="position:absolute; left:96px; bottom:40px; width:1728px; font-size:24px; color:{SUB}">{t}</p>'


def card(inner, extra=''):
    return f'<div style="{CARD}; {extra}">{inner}</div>'


def bridge(t, c=NAVY, soft=NAVY_S, ic='Lightbulb'):
    return (f'<div style="display:flex; align-items:center; gap:18px; padding:18px 26px; background:{soft}; border-left:6px solid {c}; border-radius:10px">'
            f'{icon(ic, c)}<p style="font-size:27px; font-weight:600; line-height:1.4; color:{c}">{t}</p></div>')


NEW = pill('중간보고 뒤', AMBER, AMBER_S)


def content(sid, lab, title, body, note, footer='', new=False, lead=''):
    top = f'<div style="display:flex; align-items:center; gap:18px">{label(lab)}{NEW if new else ""}</div>'
    lead_html = p(lead, 28, SUB) if lead else ''
    return (f'<section id="{sid}" data-transition="fade" style="background:{BG}; color:{INK}; font-family:{BODYF}; padding:72px 96px 120px; display:flex; flex-direction:column; gap:14px">'
            f'{top}{h2(title)}{lead_html}<div style="flex:1; display:flex; flex-direction:column; justify-content:center; gap:28px">{body}</div>'
            f'{foot(footer) if footer else ""}<aside>{esc(note)}</aside></section>')


def frame(img, alt, url, w, h):
    return (f'<div style="width:{w}px; display:flex; flex-direction:column; background:{CARDBG}; border:1px solid {LINE2}; border-radius:14px; {SHADOW}; overflow:hidden; flex-shrink:0">'
            f'<div style="display:flex; gap:10px; align-items:center; padding:10px 18px; background:{SOFT}; border-bottom:1px solid {LINE}">'
            + ''.join(f'<div style="width:12px; height:12px; background:{c}; border-radius:256px"></div>' for c in ('#d9534f', '#e0a43a', '#4caf6a'))
            + f'<p style="font-family:{MONOF}; font-size:24px; white-space:nowrap; color:{SUB}; padding:0 0 0 12px">{url}</p></div>'
            f'<img src="{img}" alt="{alt}" style="width:{w}px; height:{h}px; object-fit:contain; background:{CARDBG}"></div>')


def figure(img, alt, w, h):
    return (f'<div style="display:flex; background:{CARDBG}; border:1px solid {LINE}; border-radius:14px; padding:16px; {SHADOW}; flex-shrink:0">'
            f'<img src="{img}" alt="{alt}" style="width:{w}px; height:{h}px; object-fit:contain"></div>')


def phone(img, alt, h, ratio, cap=None):
    w = round(h * ratio)
    ph = (f'<div style="padding:10px; background:#1F2A33; border-radius:36px; {SHADOW}; display:flex">'
          f'<img src="{img}" alt="{alt}" style="width:{w}px; height:{h}px; object-fit:cover; border-radius:26px; background:{CARDBG}"></div>')
    if not cap:
        return ph
    return f'<div style="display:flex; flex-direction:column; align-items:center; gap:12px">{ph}<p style="font-size:24px; font-weight:600; color:{INK}">{cap}</p></div>'


ARROW = f'<div style="display:flex; align-items:center"><x-shape kind="arrow-right" style="background:{LINE2}; width:40px; height:24px"></x-shape></div>'


def chips(steps, color=NAVY, soft=NAVY_S):
    # 한 줄 흐름 — 시나리오 장 위쪽
    out = []
    for i, (n, t) in enumerate(steps):
        if i:
            out.append(ARROW)
        out.append(f'<div style="flex:1; display:flex; align-items:center; gap:14px; padding:14px 20px; background:{soft}; border:1px solid {color}; border-radius:12px">'
                   f'<p style="font-family:{MONOF}; font-size:24px; font-weight:700; color:{color}; white-space:nowrap">{n}</p><p style="font-size:25px; font-weight:600; line-height:1.3; color:{INK}">{t}</p></div>')
    return '<div style="display:flex; gap:10px; align-items:stretch">' + ''.join(out) + '</div>'


def point(n, t, d=''):
    return (f'<div style="display:flex; gap:16px; align-items:flex-start"><p style="font-family:{MONOF}; font-size:26px; font-weight:700; color:{NAVY}; width:40px; flex-shrink:0">{n}</p>'
            f'<div style="display:flex; flex-direction:column; gap:4px">{h3(t, 29)}{p(d, 24) if d else ""}</div></div>')


def table(head, rows, widths, size=24):
    th = ''.join(f'<th style="width:{w}; text-align:left">{h}</th>' for h, w in zip(head, widths))
    trs = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table style="width:1728px; font-size:{size}px; color:{INK}; font-family:{BODYF}"><tr style="background:{SOFT}">{th}</tr>{trs}</table>'


S = []
add = lambda sid, html: S.append((sid, html))
cur = LT['runs']['current']

# ════════ Ⅰ. 들어가며 ════════
add('cover', f'<section id="cover" data-transition="fade" style="background:{BG}; color:{INK}; font-family:{BODYF}; padding:128px 176px; display:flex; flex-direction:column; gap:20px">{DOTS}'
    f'<div style="flex:1"></div><div style="display:flex"><p style="font-family:{MONOF}; font-size:24px; letter-spacing:2px; color:{NAVY}; background:{NAVY_S}; border:1px solid {LINE}; border-radius:999px; padding:8px 24px">SPOISM ERP · 최종 보고</p></div>'
    f'<h1 style="font-family:{HEADF}; font-size:160px; font-weight:900; line-height:1.05; letter-spacing:-2px; color:{INK}">스포이즘 ERP</h1>'
    f'<p style="font-size:52px; font-weight:500; color:{SUB}">최종 보고서</p>'
    f'<p style="font-size:32px; color:{SUB}">아파트 · 오피스텔 커뮤니티 시설 위탁운영사의 본사 · 지점 · 회원 관리 시스템</p><div style="height:36px"></div>'
    f'<p style="font-family:{MONOF}; font-size:28px; color:{SUB}"><b>작성</b>&#160; 박정현 &#160;&#160;·&#160;&#160; <b>기준일</b>&#160; 2026-12-08</p><div style="flex:1"></div>'
    f'<aside>최종 제출물 "최종 보고서". 발표 없이 혼자 넘겨 읽는 덱이다(중간보고서와 같은 형식). 14주차 최종 발표 덱과는 별개다. 함께 낸 것: 증빙자료(RFP 이행 증빙 PDF, 운영 부하 측정 원본, 최종 시연에 쓴 계약 문서), 주차별 발표자료(1~6주차, 중간보고서, 10~14주차), 산출물 8종.</aside></section>')

def sbox(k, t, d):
    return card(label(k) + h3(t, 32) + d, 'flex:1')
chapters = [('Ⅱ', '맥락', '사업 구조 · 만든 것 · 본사 / 지점 / 회원의 하루'), ('Ⅲ', '설계', '깨지면 안 되는 규칙 셋 · 계약 문서 · 동시 요청 · 권한과 시스템'),
            ('Ⅳ', 'RFP 이행', '72조항을 어떻게 판정했나 · 영역별 요약 세 장'), ('Ⅴ', '확인', '자동 테스트 · 운영 부하 · 써 보며 고친 것 · 장애 대응'),
            ('Ⅵ', '진행 경과', '14주 타임라인 · 중간보고 뒤 달라진 것'), ('Ⅶ', '마무리', '약속한 것의 결과 · 한계 · 배운 것 · 직접 써 보기')]
chap = ''.join(f'<div style="display:flex; align-items:center; gap:18px; padding:10px 0; border-bottom:1px solid {LINE}"><p style="font-family:{MONOF}; font-size:26px; font-weight:700; color:{NAVY}; width:40px">{a}</p>'
               f'<p style="font-family:{HEADF}; font-size:28px; font-weight:700; color:{INK}; width:150px; flex-shrink:0">{b}</p><p style="font-size:24px; color:{SUB}">{c}</p></div>' for a, b, c in chapters)
add('summary', content('summary', 'Ⅰ. 들어가며 · 한 장 요약', '위탁운영 회사의 본사 · 지점 · 회원 시스템을 끝까지 만들었습니다',
    '<div style="display:flex; gap:28px; align-items:stretch">'
    '<div style="flex:1; display:grid; grid-template-columns:1fr 1fr; gap:20px">'
    + sbox('무엇을', '위탁운영 계약 현장을 관리하는 ERP', p('지점은 매장이 아니라 아파트 · 오피스텔과 맺은 계약 현장', 25))
    + sbox('누구를 위해', '본사 · 지점 관리자 · 직원 · 회원', p('관리자 웹은 직원 계정, 회원은 휴대폰 웹 앱', 25))
    + sbox('RFP를 어디까지', f'{N_DONE + N_ADJ}/{DEN} 충족', p(f'72조항에서 해당 없음 {N_NA} · 의도적 제외 {N_EXC}을 뺀 분모. 72조항 전부로는 {round(100 * (N_DONE + N_ADJ) / 72)}%', 25))
    + sbox('어떻게 확인했나', '테스트 682건 · 화면 36건', p('실DB 자동 테스트 · 역할별 화면 자동 테스트 · 운영 서버 부하 측정', 25))
    + '</div>'
    + card(label('이 보고서의 장') + f'<div style="display:flex; flex-direction:column">{chap}</div>'
           + p('조항별 화면과 결정 기록은 함께 낸 <b>RFP 이행 증빙(PDF)</b>, 주차별 내용은 <b>주차별 발표자료</b>에 있다.', 24), 'width:820px; flex-shrink:0')
    + '</div>',
    '한 장 요약. 무엇을: 아파트·오피스텔 커뮤니티 시설을 위탁받아 운영하는 회사(스포이즘)의 본사·지점·회원 시스템. 누구를 위해: 본사 관리자, 지점 관리자, 직원(관리자 웹), 회원(휴대폰 웹). RFP: 원문 글머리 하나를 한 조항으로 나눠 72조항 — 판정 원천은 요구사항추적표 §3. 100%를 말할 때는 분모(해당 없음 10·의도적 제외 3을 뺀 59)를 함께 밝힌다. 확인: API 자동 테스트 682건(실DB, 2026-11-30), 화면 자동 테스트 36건(CI), 운영 서버 부하 측정(2026-11-22). 실운영은 하지 않았다(D67). 중간보고서를 읽은 사람은 "중간보고 뒤" 표시가 붙은 장만 읽어도 달라진 것을 알 수 있다.',
    footer='"중간보고 뒤" 표시 — 2026-10-23 중간보고서 이후 새로 생기거나 크게 바뀐 내용'))

# ════════ Ⅱ. 맥락 ════════
add('ctx-business', content('ctx-business', 'Ⅱ. 맥락 · 사업 구조', '헬스장 체인이 아니라 위탁운영 계약 사업입니다',
    '<div style="display:flex; gap:40px; align-items:center">'
    + figure(IMG['biz'], '사업 구조 도식 — 본사가 위탁센터(지점)와 계약하고 직원을 파견하며, 직원이 이용자에게 서비스하고, 운영 데이터가 계약 갱신·영업 근거로 돌아온다', 940, 658)
    + '<div style="flex:1; display:flex; flex-direction:column; gap:26px">'
    + point('01', '지점 = 계약 현장', '소유 매장이 아니라 OO아파트와 맺은 위탁운영 계약 — 상대방 · 기간 · 상태(정상 · 갱신 임박 · 만료 · 종료)')
    + point('02', '직원은 본사가 채용해 파견', '채용 · 재배치는 본사만, 지점 관리자는 파견된 인력의 일상 관리만')
    + point('03', '운영 기록이 계약으로 돌아온다', '회원 수 · 매출 · 프로그램 실적이 갱신 판단과 신규 수주 영업의 근거')
    + bridge('RFP가 밝힌 위험: 시스템 불안정 → 민원 → 계약 해지', RED, RED_S, 'Warning')
    + '</div></div>',
    '스포이즘은 아파트·오피스텔 커뮤니티 시설(헬스장·수영장·골프연습장 등)을 위탁받아 운영하는 회사다. 지점(Branch)은 계약 현장이라 계약 회차를 갖고, 계약이 종료된 지점은 신규 활동이 막힌다. 직원은 지점이 고용하지 않고 본사가 채용해 파견한다(StaffAssignment). 이 순환 — 계약이 운영의 전제, 운영 데이터가 계약의 근거 — 이 시스템 전체의 뼈대다. 안정성은 품질이 아니라 본사 매출(계약 개수) 문제다.'))

stat = lambda n, u, cap: (f'<div style="display:flex; flex-direction:column; gap:2px; padding:16px 22px; background:{CARDBG}; border:1px solid {LINE}; border-radius:12px">'
                          f'<p style="font-family:{HEADF}; font-size:52px; font-weight:800; line-height:1.1; color:{NAVY}">{n}<span style="font-size:28px; color:{SUB}"> {u}</span></p>{p(cap, 24)}</div>')
br = lambda st, fg, bg, name: f'<div style="display:flex; align-items:center; gap:10px">{pill(st, fg, bg)}<p style="font-size:26px; font-weight:600; color:{INK}">{name}</p></div>'
add('ctx-scope', content('ctx-scope', 'Ⅱ. 맥락 · 만든 것', '관리자 웹과 회원 앱 — 역할 4개, 업무 영역 9개',
    '<div style="display:flex; gap:36px; align-items:center">'
    + frame(IMG['admin'], '관리자 웹 회원 상세 화면 — 왼쪽 메뉴, 상단 경로 표시, 회원 인적사항과 수강 내역', '관리자 웹 · 회원 상세', 900, 562)
    + phone(IMG['mHome'], '회원 앱 홈 — 지금 혼잡도와 공지', 560, 720 / 1520, '회원 앱 홈')
    + '<div style="flex:1; display:flex; flex-direction:column; gap:14px">'
    + stat(4, '역할', '본사 · 지점 관리자 · 직원 · 회원') + stat(9, '업무 영역', '계약 · 인사 · 근태 · 회원 · 예약 …') + stat(120, 'API', '경로 수') + stat(36, '테이블', 'DB(Postgres)')
    + '</div></div>'
    + '<div style="display:flex; align-items:center; gap:28px; flex-wrap:wrap">' + label('시연 지점 5곳')
    + br('정상', GREEN, GREEN_S, '서초 · 강남') + br('갱신 임박', AMBER, AMBER_S, '마포') + br('만료', GRAY, GRAY_S, '송파') + br('종료', BG, NAVY, '노원 — 신규 차단') + '</div>',
    '관리자 웹은 본사 관리자·지점 관리자·직원이 쓰고(회원 계정은 로그인 불가, D66), 회원은 휴대폰 웹 앱(홈 화면에 설치 가능한 PWA, D40·D41)을 쓴다. 업무 영역 9개: 지점·계약, 권한, 인사, 근태, 자원·문서, 회원, 예약·결제, 강사·프로그램, 혼잡도, 게시판·업무지원(권한은 계약과 함께 셈). 규모는 2026-12-08 코드에서 센 값(API 라우트 120개, DB 테이블 36개, 관리자 웹 화면 22개, 회원 웹 화면 14개). 설계 대상은 수도권 83개 지점, 시연·테스트 데이터는 계약 상태별 5개 지점에 지난 90일 운영 이력을 넣었다(D58). 캡처는 중간보고(10-22)·매뉴얼(11-15) 때 찍은 것.',
    footer='규모는 2026-12-08 코드 기준 · 설계 대상은 수도권 83개 지점'))

# 맞물림 지도
def dnode(name, sub, c, s):
    return f'<div style="flex:1; display:flex; flex-direction:column; gap:4px; padding:16px 20px; background:{CARDBG}; border:2px solid {c}; border-left:10px solid {c}; border-radius:12px"><p style="font-family:{HEADF}; font-size:28px; font-weight:700; color:{c}">{name}</p>{p(sub, 23)}</div>'
def group(title, c, s, nodes):
    return (f'<div style="flex:1; display:flex; flex-direction:column; gap:12px; padding:18px; background:{s}; border-radius:14px">'
            f'{label(title, c)}<div style="display:flex; flex-direction:column; gap:10px">{"".join(nodes)}</div></div>')
band = lambda t, sub, c, s, ic: (f'<div style="display:flex; align-items:center; gap:20px; padding:18px 28px; background:{s}; border:2px solid {c}; border-radius:14px">{icon(ic, c, 36)}'
                                 f'<p style="font-family:{HEADF}; font-size:32px; font-weight:700; color:{c}">{t}</p><p style="font-size:25px; color:{INK}">{sub}</p></div>')
flowtag = lambda t, c: f'<div style="display:flex; align-items:center; gap:12px; justify-content:center">{icon("Activity", c, 26)}<p style="font-size:24px; font-weight:600; color:{c}">{t}</p></div>'
add('ctx-map', content('ctx-map', 'Ⅱ. 맥락 · 맞물림 지도', '계약이 활동을 열고 닫고, 운영 기록은 다시 계약으로',
    band('지점 · 계약', '계약 회차(갱신 = 새 회차) · 계약서 · 해지 합의서 · 갱신 리포트', NAVY, NAVY_S, 'Key')
    + '<div style="display:flex; gap:24px; justify-content:center">' + flowtag('종료된 지점은 신규 회원 · 예약 · 게시글 · 채용 · 파견이 막힌다(409)', RED) + flowtag('회원 수 · 매출 · 실적 → 갱신 리포트', GREEN) + '</div>'
    + '<div style="display:flex; gap:18px; align-items:stretch">'
    + group('인력', AMBER, AMBER_S, [dnode('인사', '본사 채용 · 현장 파견', AMBER, AMBER_S), dnode('근태', '출퇴근 · 휴가 승인 · 업무일지', AMBER, AMBER_S), dnode('자원 · 문서', '시설 · 자산 · 문서 파일', AMBER, AMBER_S)])
    + group('회원 서비스', GREEN, GREEN_S, [dnode('회원', '지점별 등록 · PT 남은 횟수', GREEN, GREEN_S), dnode('예약 · 결제', '회차 예약 · 모의 결제 · 앱 PT 구매', GREEN, GREEN_S),
                                            dnode('프로그램 · 혼잡도', '강사 · 회차 게시 · 지금 인원', GREEN, GREEN_S)])
    + group('소통', GRAY, GRAY_S, [dnode('게시판', '본사→현장 · 현장→회원 공지', GRAY, GRAY_S), dnode('업무지원', '현장 요청 → 본사 처리', GRAY, GRAY_S)])
    + '</div>'
    + band('세부 권한', '역할 × 기능 × 동작(조회 · 입력 · 수정 · 삭제 · 출력) — 모든 화면과 API를 덮는다', NAVY, CARDBG, 'Lock'),
    '맞물림 지도. 위 띠(지점·계약)가 아래 모든 활동의 전제다 — 계약 종료(TERMINATED) 지점은 신규 활동이 409로 막히고, 과거 조회는 유지된다. 아래 영역들의 운영 기록(회원 수·매출·프로그램 실적)은 지점 운영 실적과 계약 갱신 리포트(12주차)로 다시 계약 판단에 올라간다. 중간보고 뒤 더해진 연결: 계약 회차(D69), 갱신 리포트, 회원 앱 PT 구매가 회원 PT 남은 횟수에 반영(ADR-RSV-09). 아래 띠(세부 권한, D60)는 모든 화면과 API에 걸린다.',
    new=True))

add('scn-hq', content('scn-hq', 'Ⅱ. 맥락 · 본사의 하루', '본사는 사람을 보내고, 현장을 돕고, 계약을 판단합니다',
    chips([('1', '채용 · 파견 발령'), ('2', '업무지원 요청 처리'), ('3', '지점 갱신 리포트'), ('4', '갱신하거나 해지')])
    + '<div style="display:flex; gap:28px; justify-content:center">'
    + frame(IMG['hqStaff'], '본사 직원 화면 — 직원 목록을 지점별로 묶어 보여 주고 채용 버튼이 있다', '인사 · 직원(지점별)', 820, 512)
    + frame(IMG['report'], '마포점 계약 갱신 리포트 — 계약 개요, 운영 성과 표, 월별 매출·예약 차트', '지점 상세 › 계약 갱신 리포트', 820, 512)
    + '</div>',
    '본사 관리자의 하루. ① 직원을 채용하고 현장에 파견한다(채용·재배치는 본사만). ② 현장이 올린 업무지원 요청을 처리한다(처리중·완료·반려와 답변). ③ 갱신 임박 지점(마포)의 계약 갱신 리포트 — 계약 개요와 지난 기간 운영 성과를 한 장으로, 인쇄해 입주자대표회의에 가져갈 수 있다(12주차). ④ 리포트를 근거로 갱신(새 회차 + 새 계약서)하거나 해지(해지 합의서 → 종료)한다. 최종 시연은 송파점(만료)을 갱신했다가 해지 합의서를 올리고 종료하는 흐름이었다. 캡처: 직원 화면 11-15(매뉴얼), 갱신 리포트 11-16(12주차).'))

add('scn-branch', content('scn-branch', 'Ⅱ. 맥락 · 지점의 하루', '지점 관리자는 자기 지점의 회원 · 예약 · 직원만 봅니다',
    chips([('1', '회원 등록'), ('2', '회차 · 예약 관리'), ('3', '체크인'), ('4', '휴가 승인'), ('5', '업무지원 요청')], GREEN, GREEN_S)
    + '<div style="display:flex; gap:28px; justify-content:center">'
    + frame(IMG['baRsv'], '지점 예약 관리 화면 — 예약 현황 목록과 주간 시간표', '회원 서비스 › 예약 관리', 820, 512)
    + frame(IMG['baAtt'], '지점 근태관리 화면 — 휴가 승인함, 오늘의 근태, 업무일지와 휴가 신청', '인사 › 근태관리', 820, 512)
    + '</div>',
    '지점 관리자의 하루. 자기 지점 회원을 등록하고, 강습 회차와 예약을 관리하고, 온 회원을 체크인하고, 파견된 직원의 휴가를 승인하고, 필요한 것은 본사에 업무지원 요청으로 올린다. 다른 지점 데이터는 열리지 않는다(403/404). 캡처(11-15) 뒤에 고친 것 두 가지: 휴가 승인함 첫 열에 신청자(이름 → 직원 상세)를 넣었고(11-30, log/257), 체크인한 예약도 정원을 차지해 1인 회차가 체크인 뒤에도 1/1 마감으로 보인다(ADR-RSV-10, 11-30).',
    footer='캡처 11-15 — 그 뒤 휴가 승인함에 신청자 열, 체크인한 예약도 정원에 셈(11-30)'))

add('scn-member', content('scn-member', 'Ⅱ. 맥락 · 회원의 하루', '회원은 휴대폰에서 예약하고, 결제하고, 붐비는지 봅니다',
    chips([('1', '프로그램 고르기'), ('2', '회차 예약 · 모의 결제'), ('3', '내 예약 · 취소'), ('4', '혼잡도 · 내 PT')], GREEN, GREEN_S)
    + '<div style="display:flex; gap:56px; justify-content:center; align-items:flex-end">'
    + phone(IMG['mPrograms'], '회원 앱 예약하기 — 종목·연령대·시간대 필터와 프로그램 목록', 540, 720 / 1520, '예약하기 — 골라 보기')
    + phone(IMG['sheetAfter'], '회원 앱 내 예약 — 예약 취소 확인 창, 환불 금액 안내', 540, 1082 / 2202, '내 예약 — 취소 확인')
    + phone(IMG['homePt'], '회원 앱 홈 — 내 PT 남은 횟수와 지금 혼잡도', 540, 1082 / 2202, '홈 — 내 PT · 혼잡도')
    + '</div>',
    '회원의 하루. 등록 지점의 프로그램만 보이고, 회차를 골라 예약한다. 유료 회차는 모의 결제(실제 청구 없음, 결제 회사는 바꿔 끼울 수 있게 설계 — ADR-RSV-03)로 확정된다. 취소는 확인 창에서 환불 금액을 보고 한다(13주차에 바꾼 확인 창). 홈에는 지금 혼잡도(강습 예약 인원 + 현장 입력)와 내 PT 남은 횟수가 있고, 앱에서 PT를 사면 바로 반영된다(ADR-RSV-09). 체크인한 예약은 취소 버튼이 사라진다(11-30 리허설에서 고침, log/254).'))

# ════════ Ⅲ. 설계 ════════
add('arch-rules', content('arch-rules', 'Ⅲ. 설계 · 규칙 셋과 데이터', '깨지면 안 되는 규칙 셋을 한 곳에서 지킵니다',
    '<div style="display:flex; gap:40px; align-items:center">'
    + figure(IMG['iso'], '요청 하나가 거치는 다섯 검사 — 로그인, 역할, 지점, 리소스의 지점, 동작 권한. 하나라도 아니면 401·403·404로 거절', 860, 602)
    + '<div style="flex:1; display:flex; flex-direction:column; gap:22px">'
    + point('01', '지점 데이터 격리', '지점 관리자는 자기 지점만 — 전역 가드 한 곳이 보고(D46), 빠뜨리면 테스트가 실패')
    + point('02', '계약 종료 지점 차단', '신규 회원 · 예약 · 게시글 · 채용 · 파견은 409, 과거 조회는 유지')
    + point('03', '인사 권한 분리', '채용 · 재배치는 본사만, 지점은 파견된 인력의 일상 관리만')
    + card(label('데이터가 사업을 닮게') + p('지점은 <b>계약 회차</b>를 쌓고, 직원은 지점 소속이 아니라 <b>파견 기록</b>을 가진다', 25, INK))
    + '</div></div>',
    '규칙 셋. ① 지점 격리: 컨트롤러마다 검사를 쓰지 않고 전역 BranchScopeGuard 하나가 경로·쿼리의 지점 ID와 리소스의 주인 지점을 본다(D46). 새 경로가 검사를 빠뜨리면 branch-scope-coverage 테스트가 실패하고, 다른 지점 ID로 공격하는 케이스 표(branch-isolation)가 403/404를 확인한다. ② 계약 종료 차단: 쓰기 트랜잭션 안에서 지점 행을 공유 락으로 읽어 판정한다(D70) — 종료 확정과 직렬화된다. 만료·갱신 임박은 막지 않는다. ③ 인사 권한 분리. 데이터: 지점의 계약 정보는 지점 행이 아니라 계약 회차(ContractRound)에, 직원의 근무지는 파견(StaffAssignment)에 있다.'))

add('arch-contract', content('arch-contract', 'Ⅲ. 설계 · 계약 문서', '계약은 회차로 쌓고, 종료는 해지 합의서가 있어야 합니다',
    chips([('등록', '1회차 + 계약서 → 정상'), ('갱신', '새 회차 + 새 계약서'), ('종료', '해지 합의서 → 종료, 파견도 종료'), ('보존', '실물 이관 + 회차 끝 3년 → 정리')])
    + '<div style="display:flex; gap:36px; align-items:center">'
    + frame(IMG['rounds'], '지점 상세의 계약 정보 — 계약 회차 2회차·1회차와 계약서 파일, 계약 이력', '지점 상세 › 계약 회차', 1000, 479)
    + '<div style="flex:1; display:flex; flex-direction:column; gap:18px">'
    + card(label('OCR · AI는 넣지 않았다', AMBER) + p('계약서는 지점당 하나, 몇 년에 한 번, 입력 칸은 셋 — 줄일 부담이 작고 자동 추출은 검토를 대충 하게 만든다(D69)', 25, INK))
    + card(label('내용 검증은 사람') + p('시스템은 파일이 있는지만 본다. 본사가 계약서를 보며 직접 입력하고, 모든 계약 쓰기는 변경 이력에 남는다(D68)', 25, INK))
    + '</div></div>',
    '계약 문서 처리(D68~D71, 중간보고 뒤 10주차). 지점 등록은 1회차와 계약서와 함께 정상으로 시작한다. 갱신은 새 계약서와 함께 새 회차를 만들고 상태를 정상으로 돌린다(종료 지점은 409). 정정·파일 교체는 가장 최근 회차만. 종료(TERMINATED)는 가장 최근 회차에 해지 합의서가 있어야 하고, 그 전이 때 진행 중 파견을 같은 트랜잭션에서 끝낸다(ADR-STF-07). 지난 회차를 지우는 경로는 없고, 계약 파일은 실물 이관 완료 + 회차 끝난 날 + 3년이 지나야 본사가 정리한다(D71). 중간보고 때 검토하겠다던 계약서 OCR·AI는 적용하지 않기로 했다(D69). 최종 시연은 송파점(만료)을 새 계약서로 갱신하고, 해지 합의서를 올린 뒤 종료로 바꿨다 — 캡처는 마포점 2회차 화면(11-02)이다. 종료된 지점 회원의 처리는 해지 합의서 조항으로 정한다는 전제로 설명했다.',
    new=True))

add('arch-concurrency', content('arch-concurrency', 'Ⅲ. 설계 · 동시 요청', '동시에 와도 엇갈리지 않게, 잠그는 순서를 정했습니다',
    '<div style="display:flex; gap:40px; align-items:center">'
    + figure(IMG['rsv'], '예약 한 건의 순서 — 회차를 잠그고, 내 지점·계약 종료·정원과 중복을 확인한 뒤 무료는 바로, 유료는 결제 승인 한 번으로 확정', 860, 602)
    + '<div style="flex:1; display:flex; flex-direction:column; gap:22px">'
    + point('01', '종료 확정 vs 새 등록', '쓰기 안에서 지점 행을 공유 락으로 읽어, 종료와 동시에 들어온 등록이 새지 않는다(D70)')
    + point('02', '정원 · 중복 예약', '회차를 잠그고 센다. 신청 · 확정 · <b>이용 완료</b> 예약이 모두 자리를 차지(ADR-RSV-10)')
    + point('03', '결제 · 취소 경합', '결제 승인은 한 번만 확정, 동시에 온 취소와 엇갈리지 않는다')
    + bridge('실DB에서 동시 요청을 실제로 쏘는 테스트로 확인', GREEN, GREEN_S, 'CheckCircle')
    + '</div></div>',
    '동시성(D70, 중간보고 뒤 10주차 점검). 종료 확정과 새 회원 등록·예약이 동시에 오면, 쓰기 트랜잭션 안에서 지점 행을 공유 락으로 읽기 때문에 종료가 먼저 확정되면 등록이 409, 등록이 먼저면 종료가 그 뒤에 이어진다. 정원·중복 예약은 회차 행을 잠그고 센다. 11-30 최종 리허설에서 체크인(이용 완료)한 예약이 정원에서 빠져 1인 회차가 다시 열리는 문제를 찾아, 신청·확정·이용 완료를 모두 자리로 세게 고쳤다(ADR-RSV-10). 검증: concurrency-gaps 등 실DB 동시 요청 테스트.',
    new=True))

chain = lambda t, sub, c: (f'<div style="display:flex; flex-direction:column; gap:2px; padding:14px 22px; background:{CARDBG}; border:2px solid {c}; border-radius:12px">'
                           f'<p style="font-family:{HEADF}; font-size:28px; font-weight:700; color:{c}">{t}</p>{p(sub, 23)}</div>')
down = f'<div style="display:flex; justify-content:center"><x-shape kind="arrow-down" style="background:{LINE2}; width:24px; height:30px"></x-shape></div>'
add('arch-system', content('arch-system', 'Ⅲ. 설계 · 권한과 시스템', '권한은 기능 × 동작으로, 시스템은 무료 · 저비용 운영 구성으로',
    '<div style="display:flex; gap:40px; align-items:center">'
    + frame(IMG['perm'], '권한 관리 화면 — 지점 관리자 역할의 기능별 조회·입력·수정·삭제·출력 체크 표', '권한 관리 › 역할 기본 권한', 960, 600)
    + '<div style="flex:1; display:flex; flex-direction:column; gap:6px">'
    + chain('브라우저 · 휴대폰', '관리자 웹 · 회원 웹 /m/', GRAY) + down
    + chain('Cloudflare Worker', '화면 파일 · API 중계 · 로그인 요청 제한', NAVY) + down
    + chain('AWS Lambda(서울)', 'NestJS API · 동시 실행 상한 10', NAVY) + down
    + chain('Supabase Postgres(서울)', '세션 풀러 · Pool Size 30', NAVY)
    + '<div style="height:10px"></div>' + p('배포 때 헬스체크 통과 뒤 옛 버전을 지워 DB 연결을 푼다(D83)', 24, INK)
    + '</div></div>',
    '세부 권한(D60): 역할마다 기본값(기능 × 조회·입력·수정·삭제·출력)을 두고 사람마다 예외를 준다. 권한이 없으면 버튼이 보이지 않고 서버(전역 PermissionGuard)도 막는다. 시스템: 정적 화면과 API 중계는 Cloudflare Worker, API는 AWS Lambda 서울(동시 실행 상한 10, 넘친 요청은 503으로 바로 거절 — D37·D42), DB는 Supabase Postgres 세션 풀러(D49). 중간보고 뒤 11-30 배포 직후 옛 버전 실행 환경이 풀러 자리를 쥐고 있어 로그인이 막힌 일이 있어(Ⅴ장), 배포 워크플로가 옛 버전을 지우게 했다(D83).'))

# ════════ Ⅳ. RFP 이행 ════════
scard = lambda n, s, fg, bg, d: (f'<div style="flex:1; display:flex; flex-direction:column; gap:6px; padding:20px 24px; background:{bg}; border-radius:12px">'
                                 f'<p style="font-family:{HEADF}; font-size:64px; font-weight:900; line-height:1; color:{fg}">{n}</p><p style="font-size:27px; font-weight:700; color:{fg}">{s}</p>{p(d, 23, INK)}</div>')
segs = [(N_DONE, GREEN), (N_ADJ, NAVY), (N_EXC, GRAY), (N_NA, LINE2)]
barhtml = '<div style="display:flex; width:1728px; height:40px; border-radius:8px; overflow:hidden">' + ''.join(f'<div style="width:{round(1728 * n / 72)}px; height:40px; background:{c}"></div>' for n, c in segs) + '</div>'
add('rfp-count', content('rfp-count', 'Ⅳ. RFP 이행 · 판정 방법', f'원문 글머리 하나를 한 조항으로 — 72조항을 다섯 상태로 판정했습니다',
    '<div style="display:flex; gap:16px">'
    + scard(N_DONE, '완료', GREEN, GREEN_S, '원문대로 구현')
    + scard(N_ADJ, '조정', NAVY, NAVY_S, '결정 근거가 있는 방식 변경')
    + scard(N_PART, '부분', AMBER, AMBER_S, '13주차에 0이 됐다')
    + scard(N_EXC, '의도적 제외', GRAY, GRAY_S, '근거 자료 없는 분석 3건')
    + scard(N_NA, '해당 없음', GRAY, BG, '발주기관 · 계약 · 대면 행위')
    + '</div>' + barhtml
    + '<div style="display:flex; gap:20px; align-items:stretch">'
    + card(label('분모') + h3(f'{N_DONE + N_ADJ} / (72 − 해당 없음 {N_NA} − 의도적 제외 {N_EXC}) = {N_DONE + N_ADJ}/{DEN}', 34) + p(f'72조항 전부로는 {N_DONE + N_ADJ}/72 = {round(100 * (N_DONE + N_ADJ) / 72)}% — 100%를 말할 때는 분모를 함께 밝힌다(D82)', 25), 'flex:1.3')
    + card(label('영역별') + p(f'기능 · 성능 29조항 → <b>28/28</b><br>시스템 · 데이터 · 보안 · 제약 25조항 → <b>18/18</b><br>과업 · 산출물 · 개념도 18조항 → <b>13/13</b>', 26, INK), 'flex:1')
    + '</div>',
    '판정 방법. RFP 원문의 글머리 하나를 한 조항으로 나눠 72조항이 됐다. 판정 원천은 요구사항추적표 §3 하나이고, 이 장의 숫자도 거기서 읽었다. 상태: 구현(완료) 52, 조정 7(모의 결제·혼잡도 수동 입력·PG 연계 문서 확인 등 결정 근거가 있는 방식 변경), 부분 0(13주차에 N7-3을 조정으로 옮기며 0), 의도적 제외 3(T2-1 유사 기업 분석·P2-2 기대효과 분석·P2-3 유사기업 매뉴얼 분석 — 근거 자료 없이 쓰면 지어낸 값), 해당 없음 10(발주기관 승인·납품 계약·하자보수·대면 교육 등). 충족률 분모는 해당 없음과 의도적 제외를 뺀 59(D82, 2026-11-23). 분모 경위: 10월 조항 수 전부 81% → 11-09 해당 없음 제외(D76) → 11-23 의도적 제외도 제외(D82). 조항별 화면과 결정 기록은 RFP 이행 증빙(PDF).',
    footer='판정 원천: 요구사항추적표 §3 · 조항별 화면과 결정 기록은 함께 낸 RFP 이행 증빙(PDF)'))

ST = {'구현': ('완료', GREEN, GREEN_S), '조정': ('조정', NAVY, NAVY_S), '해당 없음': ('해당 없음', GRAY, BG), '미구현': ('의도적 제외', GRAY, GRAY_S)}
def verdict(ids):
    out = {}
    for i in ids:
        s = next(c['status'] for c in CL if c['id'] == i)
        out[s] = out.get(s, 0) + 1
    return ' · '.join(f'{ST[k][0]} {v}' for k, v in out.items())
def rowfor(name, ids, text):
    return [f'<b>{name}</b>', verdict(ids), text]
FUNC = [
    ('권한관리', ['F1-1', 'F1-2', 'F1-3', 'F1-4', 'F1-5'], '역할 넷 + 기능 × 동작 세부 권한, 지점 검사는 한 곳에서'),
    ('인사정보', ['F2-1', 'F2-2', 'F2-3'], '본사 채용 · 파견, 직원 한 명을 한 화면에, 변경은 신청 · 승인'),
    ('근태', ['F3-1', 'F3-2', 'F3-3'], '출퇴근 · 휴가 신청과 승인 · 업무일지, 본사는 지점별 현황'),
    ('게시판', ['F4-1', 'F4-2', 'F4-3'], '본사→현장 · 현장→회원 게시판, 교육자료, 시설별 공지'),
    ('회원', ['F5-1', 'F5-2'], '회원 한 명의 수강 · 예약 · 결제 · PT를 한 화면에, 지점 격리'),
    ('예약 · 결제', ['F6-1', 'F6-2'], '회원 앱 예약 + <b>모의 결제</b>(조정) · 결제 조회 방식은 원문이 "추후 논의"'),
    ('강사 · 프로그램', ['F7-1', 'F7-2'], '지점별 강사 · 프로그램, 종목 · 시간대 · 연령대로 골라 보기'),
    ('혼잡도', ['F8-1', 'F8-2'], '5단계 표시, 강습 예약은 자동 + 현장 인원은 <b>직원 입력</b>(조정)'),
    ('가용성', ['F10-1', 'F10-2', 'F10-3', 'F10-4', 'F10-5'], '<b>CPU 대신 처리 시간</b>(조정), 메모리 경보, 넘친 요청만 거절'),
    ('성능', ['F11-1', 'F11-2'], '요청당 약 110ms → 40ms, 3초 · 15초 넘으면 화면에 알림'),
]
add('rfp-func', content('rfp-func', 'Ⅳ. RFP 이행 · 기능과 성능', f'기능 · 성능 — 원문이 "추후 논의"로 둔 하나를 빼고 28/28',
    table(['요구사항', '판정', '무엇으로 충족했나'], [rowfor(*r) for r in FUNC], ['18%', '24%', '58%'], 25),
    '기능·성능 29조항. 해당 없음 1(F6-2 결제 조회 방식 — 원문이 "추후 논의")을 빼고 28조항 모두 구현 또는 조정. 조정 3: F6-1 모의 결제(실제 카드 결제 대신, 결제 회사를 바꿔 끼울 수 있게 설계 — D5·D6·ADR-RSV-03), F8-2 혼잡도의 현장 인원은 직원 입력(입장 기록 장비가 없다 — D10, 30분 넘게 입력이 없으면 경고), F10-1 CPU 평균 90% 이하를 요청별 실행 환경과 처리 시간 측정으로(서버리스라 CPU를 나눠 쓰지 않는다 — D37·D42·D50). 조항별 한 줄과 화면은 RFP 이행 증빙.'))

SYS = [
    ('시스템 도입', ['N1-1', 'N1-2'], '발주기관이 없어 승인 절차 없음 — 배포 절차는 문서로'),
    ('설치 · 운영', ['N2-1', 'N2-2', 'N2-3'], '보안약점 49항목 점검 · 취약점 0건, 외부 검증 · 확약서는 대상 없음'),
    ('데이터 관리', ['N3-1', 'N3-2'], '데이터 정의 한 곳, DB가 규칙을 지키고 중요 변경은 이력, 점검 쿼리'),
    ('온라인 도움말', ['N4-1', 'N4-2'], '모든 화면에 도움말, 오류마다 "해결" 한 줄'),
    ('메시지', ['N5-1'], '저장 알림, 되돌리기 어려운 작업은 확인 창'),
    ('UI / UX', ['N6-1', 'N6-2', 'N6-3', 'N6-4', 'N6-5', 'N6-6'], '공통 디자인 값, 지금 할 일 모음, <b>위치 지도 → 경로 표시</b>(조정)'),
    ('UI 보안', ['N7-1', 'N7-2', 'N7-3'], '전화번호 가림 · 열람 기록, <b>PG 연계는 문서 확인</b>(조정)'),
    ('보안 요건', ['N8-1', 'N8-2'], '보안관리계획, 위탁계약 서명은 실운영 때 할 일'),
    ('하자보수', ['N9-1', 'N9-2'], '납품 계약이 없어 대상 없음'),
    ('규정 준수', ['N10-1', 'N10-2'], '라이브러리 243개 라이선스 확인, 이미지 · 아이콘 직접 제작'),
]
add('rfp-system', content('rfp-system', 'Ⅳ. RFP 이행 · 시스템과 제약', '시스템 · 데이터 · 보안 · 제약 — 대상이 있는 18조항은 모두 18/18',
    table(['요구사항', '판정', '무엇으로 충족했나'], [rowfor(*r) for r in SYS], ['18%', '24%', '58%'], 25),
    '시스템~제약 25조항. 해당 없음 7(발주기관 승인 2·외부 검증·확약서·업무위탁 계약 서명·하자보수 2)을 빼고 18조항이 구현 16·조정 2. 조정: N6-3 "페이지 위치를 지도(MAP) 형태로"를 경로 표시(홈 › 메뉴 › 화면)로 해석(D51), N7-3 결제 시스템의 금융·보안기관 연계 가능 여부는 문서로 확인하고 결제 어댑터로 설계, 테스트 키 실제 호출은 실운영을 하지 않아 생략(D67·D82). 해당 없음은 포트폴리오 프로젝트에 발주기관·납품 계약이 없어서다.'))

TASK = [
    ('과업1 · 현황 분석', ['T1-1', 'T1-2'], '지점 현황 · 조직 · 자원 분석(기업 분석 문서)'),
    ('과업2 · 시스템 제안', ['T2-1', 'T2-2', 'T2-3', 'T2-4'], '제안 · 영역별 설계 · 디자인 시스템, <b>유사 기업 분석은 제외</b>'),
    ('과업3 · 개발', ['T3-1', 'T3-2'], '기능 · 성능 전부 구현 · 운영 배포, 검수 · 도입은 대상 없음'),
    ('과업4 · 교육', ['T4-1', 'T4-2'], '역할별 매뉴얼 + 앱 안 도움말, 대면 교육은 대상 없음'),
    ('산출물1 · 앱', ['P1'], '<b>관리자 웹 + 회원 모바일 웹</b>(조정 — 네이티브 앱 아님)'),
    ('산출물2 · 분석', ['P2-1', 'P2-2', 'P2-3'], '기업 분석 · 제안서, <b>기대효과 · 매뉴얼 분석은 제외</b>'),
    ('산출물3 · 계획서', ['P3'], '<b>아키텍처 설계서와 작업 절차</b>로 대신(조정)'),
    ('산출물4 · 5', ['P4', 'P5'], '단계별 진행 보고서 5부 · 역할별 교육 자료'),
    ('개념도', ['C1'], '현장 업무일지 · 지원 요청 ↔ 본사 근태 현황'),
]
add('rfp-tasks', content('rfp-tasks', 'Ⅳ. RFP 이행 · 과업과 산출물', '과업 · 산출물 — 13/13, 근거 없는 분석 셋은 일부러 뺐습니다',
    table(['요구사항', '판정', '무엇으로 냈나'], [rowfor(*r) for r in TASK], ['20%', '28%', '52%'], 25),
    '과업·산출물·개념도 18조항. 해당 없음 2(T3-2 검수·도입, T4-2 대면 교육), 의도적 제외 3을 빼고 13조항이 구현 11·조정 2. 의도적 제외: T2-1 유사 기업체 시스템 분석·P2-3 유사기업 매뉴얼 분석(비교할 회사 자료에 접근할 수 없다), P2-2 도입 기대효과 분석(실제 매출·계약 데이터 없이 숫자를 예측하면 지어낸 값이 된다). 조정: P1 앱 하나 대신 관리자 웹과 회원 모바일 웹(PWA — D40·D41·D45), P3 개발 작업계획서 대신 아키텍처 설계서와 도메인 사이클 절차. 산출물 8종은 최종 제출 묶음 04_산출물에 있다.'))

# ════════ Ⅴ. 확인 ════════
add('verify-tests', content('verify-tests', 'Ⅴ. 확인 · 자동 테스트와 보안', '규칙은 사람이 아니라 자동 테스트가 지킵니다',
    '<div style="display:flex; gap:40px; align-items:center">'
    + '<div style="flex:1; display:flex; flex-direction:column; gap:20px">'
    + '<div style="display:flex; gap:16px">' + stat(682, '건', 'API 자동 테스트(실DB)') + stat(36, '건', '역할별 화면 자동 테스트') + '</div>'
    + point('01', '규칙마다 공격 케이스', '다른 지점 ID · 종료 지점 · 권한 없는 역할로 일부러 요청해 403 · 409를 확인')
    + point('02', '커밋 전과 PR마다', '커밋 전 검사(lint · 빌드 · 테스트)와 CI가 매번 전부 돌린다')
    + point('03', '보안', '개발보안 49항목 점검 · 알려진 취약점 0건 · 변경 이력 20종')
    + '</div>'
    + frame(IMG['audit'], '변경 이력 화면 — 언제, 누가, 어느 지점의 무엇을 바꿨는지 목록', '시스템 › 변경 이력', 880, 550)
    + '</div>',
    '자동 테스트. API jest 62개 파일 682건 — 테스트 전용 실DB(Postgres)에서 돈다(2026-11-30, 비정상 접근·ADR-RSV-10·신청자 포함). 화면 자동 테스트(Playwright) 36건 — 역할별 핵심 경로, CI에서만. 그 밖 화면은 lint·빌드(타입체크)와 시연 데이터 점검이라 "검증되지 않음"으로 남긴다. 격리·계약·인사 권한 테스트가 실패하면 기대값을 바꾸지 않고 코드를 고친다는 규칙을 지켰다. 보안: 행정안전부 보안약점 49항목 점검표, npm audit 취약점 0, 비밀값·DB 비밀번호는 저장소 밖, 계약·권한·인사 등 중요한 변경 20종은 같은 트랜잭션으로 변경 이력에 남는다.'))

lt = lambda n, u, cap, c=NAVY: (f'<div style="{CARD}; flex:1"><p style="font-family:{HEADF}; font-size:80px; font-weight:900; line-height:1; color:{c}">{n}<span style="font-size:34px; font-weight:700"> {u}</span></p>{p(cap, 25, INK)}</div>')
phases = ''.join(f'<div style="flex:{t["end"] - t["start"]}; display:flex; flex-direction:column; gap:6px; padding:14px 16px; background:{bg}; border-radius:10px">'
                 f'<p style="font-family:{MONOF}; font-size:24px; font-weight:700; color:{fg}">{t["id"]} · {t["rate"]}</p><p style="font-size:24px; font-weight:600; color:{INK}">{t["label"]}</p></div>'
                 for t, (fg, bg) in zip(LT['timeline'], [(NAVY, NAVY_S), (GREEN, GREEN_S), (RED, RED_S), (GREEN, GREEN_S)]))
add('verify-load', content('verify-load', 'Ⅴ. 확인 · 운영 부하', '운영 서버에 일부러 부하를 걸어, 넘쳐도 무너지지 않는 것을 봤습니다',
    f'<div style="display:flex; gap:12px">{phases}</div>'
    + '<div style="display:flex; gap:18px">'
    + lt(cur['s2Rejected'], '건', f'평소 부하 15,000건 중 거절 — 응답 p95 약 {cur["s2P95ms"] / 1000:.2f}초', GREEN)
    + lt(cur['s3OkRps'], '건/초', '과부하(300건/초)에서 실제로 처리한 양 — 나머지는 바로 거절')
    + lt(f'{cur["s3RejectP95ms"] / 1000:.3f}', '초', '거절 응답 p95 — 기다리게 하지 않고 바로 "잠시 뒤 다시"', AMBER)
    + lt(cur['s3Failed'], '건', '오류(실패) — 과부하가 끝난 뒤 30초 안에 평소로 회복', GREEN)
    + '</div>'
    + bridge('10월에 본 순간 몰림 거절(38 · 47건)은 이번에 재현되지 않았다 — 원인은 미확인이라 "해결"이 아니라 "재현 안 됨"', AMBER, AMBER_S, 'Warning'),
    f'운영 부하 측정(2026-11-22, log/239). 사용자 PC에서 k6로 운영 Lambda에 직접: 로그인 몰림(0→40명) → 평소 부하 50건/초 5분 → 과부하 300건/초 1분 → 회복 50건/초. 결과(조회 8종): 로그인 거절 0, 평소 부하 거절 0·p95 {cur["s2P95ms"]}ms, 과부하 때 성공 약 {cur["s3OkRps"]}건/초(동시 실행 상한 10이 만든 천장)·나머지 {cur["s3Rejected"]:,}건은 p95 {cur["s3RejectP95ms"]}ms로 바로 거절(503)·실패 0, 회복 구간 첫 30초 실패 0. 기준 12개 모두 통과. 10월 측정(D50) 때와 같은 조회 4종으로도 같은 결과. 원본 결과 파일은 증빙자료 폴더(운영부하측정_2026-11-22). 서버 처리 시간 W는 이번에 다시 재지 않았다.',
    footer='2026-11-22 · k6 · 운영 Lambda 직접 · 기준 12개 모두 통과 · 원본은 증빙자료 폴더', new=True))

add('verify-usage', content('verify-usage', 'Ⅴ. 확인 · 써 보며 고친 것', '테스트가 못 잡은 것은 직접 써 보며 찾았습니다',
    '<div style="display:flex; gap:44px; align-items:center">'
    + '<div style="display:flex; gap:28px; align-items:flex-end">'
    + phone(IMG['sheetBefore'], '고치기 전 — 취소 확인 창 없이 목록이 회색으로 덮인 화면', 560, 1082 / 2202, '전')
    + phone(IMG['sheetAfter'], '고친 뒤 — 아래에서 올라오는 확인 창에 환불 금액과 유지하기 · 예약 취소 버튼', 560, 1082 / 2202, '뒤 — 확인 창')
    + '</div>'
    + '<div style="flex:1; display:flex; flex-direction:column; gap:18px">'
    + point('01', '확인 시트', '취소 확인을 아래에서 올라오는 창으로, 환불 금액을 먼저(13주차)')
    + point('02', '체크인 뒤 취소 버튼', '체크인한 예약은 버튼을 감추고, 돌아오면 목록을 새로 받는다')
    + point('03', '체크인한 회차 정원', '이용 완료 예약도 자리를 차지 — 1인 회차가 1/1 마감')
    + point('04', '휴가 승인함 신청자', '누가 신청했는지 보이게, 이름 → 직원 상세')
    + bridge('발견 → 실패하는 테스트 → 수정 → 통과, 같은 순서로', GREEN, GREEN_S, 'CheckCircle')
    + '</div></div>',
    '운영에서 써 보며 고친 것. 13주차: 회원 앱 취소 확인을 바텀 시트로 바꾸고 환불 금액을 먼저 보이게(캡처 전·뒤), 회차 없는 카드 정리. 11-30 최종 리허설(사용자가 운영 서버에서 시연을 한 번 돌림): ① 체크인한 예약에 취소 버튼이 남아 누르면 409 → 버튼을 감추고 화면에 돌아오면 목록을 새로 받게(log/254) ② 체크인한 회차가 주간 시간표에서 정원이 빈 것으로 보임 → 이용 완료 예약도 자리로 셈(ADR-RSV-10, log/255) ③ 휴가 승인함에 신청자가 없음 → 신청자 열(log/257). 각각 먼저 실패하는 테스트를 쓰고 고쳤다.',
    new=True))

tl = lambda t, d, c=NAVY: (f'<div style="display:flex; gap:20px; align-items:flex-start"><p style="font-family:{MONOF}; font-size:26px; font-weight:700; color:{c}; width:110px; flex-shrink:0">{t}</p>'
                           f'<p style="font-size:26px; line-height:1.4; color:{INK}">{d}</p></div>')
add('verify-incident', content('verify-incident', 'Ⅴ. 확인 · 장애 대응', '배포 직후 로그인이 막혔고, 원인을 찾아 다시 안 나게 했습니다',
    '<div style="display:flex; gap:28px; align-items:stretch">'
    + card(label('시간선 · 2026-11-30', RED)
           + tl('14:21', '배포 — 헬스체크는 통과')
           + tl('14:26', '오류 경보 메일 · 로그인 불가 — 부팅 중 "세션 자리 없음"', RED)
           + tl('14:4x', 'Pool Size 15 → 30, DB 재시작 — 그래도 안 됨', AMBER)
           + tl('15:08', '새 버전 발행 · 별칭 이동 · <b>옛 버전 삭제</b> → 로그인 됨', GREEN)
           + tl('15:17', '다음 배포부터 워크플로가 옛 버전을 자동 삭제', GREEN), 'flex:1.25')
    + '<div style="flex:1; display:flex; flex-direction:column; gap:18px">'
    + card(label('원인') + p('별칭을 옮긴 뒤에도 <b>얼어 있는 옛 버전 실행 환경</b>이 DB 풀러 자리를 쥐고 있어, 새 버전이 붙지 못했다', 25, INK))
    + card(label('틀렸던 짐작', AMBER) + p('풀 크기를 늘리면 · DB를 재시작하면 풀린다고 봤다 — 풀러는 공유 서비스라 그대로였다', 25, INK))
    + card(label('재발 방지', GREEN) + p('배포 워크플로 마지막 단계: 헬스체크 60초 뒤 옛 버전 전부 삭제(D83) · 발표 당일 배포 금지', 25, INK))
    + '</div></div>',
    '운영 장애 하나(2026-11-30, log/256, D83). 리허설 버그 수정을 배포한 직후 CloudWatch 오류 경보. Lambda 로그에 부팅 중 PrismaClientInitializationError(EMAXCONNSESSION, session mode pool_size 15). 처음엔 풀 크기 부족으로 보고 30으로 늘렸고, 다음엔 DB 재시작을 했지만 로그인은 계속 502였다 — 막힌 곳은 DB가 아니라 풀러의 세션 클라이언트 자리였고, 별칭을 옮긴 뒤에도 옛 버전 실행 환경이 자리를 쥐고 있었다. 환경 변수 하나를 바꿔 새 버전을 발행하고 별칭을 옮긴 뒤 옛 버전을 지우자 풀렸다(15:08). 재발 방지로 배포 워크플로가 헬스체크 60초 뒤 옛 버전을 모두 지운다(첫 실행 15:17 성공). 트랜잭션 모드 복귀는 채택하지 않았다(사용자 결정).',
    new=True))

# ════════ Ⅵ. 진행 경과 ════════
WEEKS = [
    ('1~6주차', '09-07 ~ 10-12', '분석 · 설계 → 시제품 · 배포 → 실DB → Lambda · 성능 → 회원 웹', '1~6주차 발표자료', NAVY, NAVY_S),
    ('7~9주차', '중간고사', '발표 대신 중간보고서(55장) · RFP 재대조', '중간보고서', GRAY, GRAY_S),
    ('10주차', '11-02', '계약 관리 끝까지(D68~D71) · 계약서 OCR · AI 검토 · 동시성 점검', '10주차 발표자료', AMBER, AMBER_S),
    ('11주차', '11-09', '사용감(단계 줄이기) · 문서 파일 · 운영 실적 차트', '11주차 발표자료', AMBER, AMBER_S),
    ('12주차', '11-16', '좁은 화면 · 갱신 리포트 · 검증 공백 보강', '12주차 발표자료', AMBER, AMBER_S),
    ('13주차', '11-23', '운영 부하 재측정 · 회원 앱 PT 흐름 · RFP 분모(D82)', '13주차 발표자료', AMBER, AMBER_S),
    ('14주차', '최종 발표', '시연 세 사이클 · 리허설에서 고친 것 · 제출 묶음', '14주차 발표자료', GREEN, GREEN_S),
]
wrow = ''.join(f'<div style="display:flex; align-items:center; gap:24px; padding:14px 24px; background:{CARDBG}; border:1px solid {LINE}; border-left:8px solid {c}; border-radius:10px">'
               f'<p style="font-family:{HEADF}; font-size:28px; font-weight:700; color:{c}; width:140px; flex-shrink:0">{w}</p>'
               f'<p style="font-family:{MONOF}; font-size:24px; color:{SUB}; width:190px; flex-shrink:0">{d}</p>'
               f'<p style="flex:1; font-size:26px; color:{INK}">{t}</p>{pill(f, c, s)}</div>' for w, d, t, f, c, s in WEEKS)
add('prog-timeline', content('prog-timeline', 'Ⅵ. 진행 경과 · 타임라인', '14주 — 앞 절반은 만들고, 뒤 절반은 끝까지 다듬고 확인했습니다',
    f'<div style="display:flex; flex-direction:column; gap:10px">{wrow}</div>',
    '전체 타임라인. 매주 진행 상황을 발표했고, 7~9주차는 중간고사라 발표 대신 중간보고서를 냈다. 오른쪽 이름은 최종 제출 묶음 03_주차별발표자료의 파일 이름이다. 1~6주차의 자세한 흐름은 다음 장과 중간보고서 Ⅵ장. 10~14주차가 "중간보고 뒤"이고 다음 세 장에서 펼친다.'))

mile = lambda w, t, d: (f'<div style="flex:1; display:flex; flex-direction:column; gap:8px; padding:22px; background:{CARDBG}; border:1px solid {LINE}; border-top:6px solid {NAVY}; border-radius:12px">'
                        f'{mono(w)}{h3(t, 28)}{p(d, 23)}</div>')
add('prog-before-mid', content('prog-before-mid', 'Ⅵ. 진행 경과 · 중간보고까지', '중간보고까지 — 분석에서 운영 배포까지',
    '<div style="display:flex; gap:14px; align-items:stretch">'
    + mile('1단계', '분석 · 방법', 'RFP를 조항으로 나누고, 사업 구조(계약 → 운영)를 먼저 이해 · 결정 기록 방식')
    + mile('2단계', '도메인 설계 · 시제품', '9개 영역을 하나씩 — 요구 → 핵심 결정 → 구현 → 테스트')
    + mile('3단계', '실DB · 배포', '가짜 데이터를 걷어 내고 전 영역 Postgres, 운영 배포')
    + mile('4단계', 'Lambda · 성능', '서버리스로 옮기고 부하를 재서 110ms → 40ms')
    + mile('5단계', '회원 웹 · 재대조', '회원 모바일 웹, RFP 72조항 다시 맞춰 보기 → 중간보고서')
    + '</div>'
    + bridge('중간보고 때 약속한 세 가지 — 사용감 확보 · 계약서 OCR · AI 검토 · 회원 앱 형태 재검토 (결과는 Ⅶ장)', NAVY, NAVY_S, 'PaperPlane'),
    '중간보고까지의 흐름(자세히는 함께 낸 중간보고서). ① RFP 분석과 사업 구조 이해, 결정 기록 방식(도메인 문서의 ADR, 횡단 결정 D번호). ② 도메인 사이클 — 요구 분류 → 구조를 정하는 드라이버 → 대안 비교 → ADR → 테스트. ③ 모의 데이터를 걷어 내고 전 도메인 실DB(D36). ④ AWS Lambda로 옮기고(D37) 운영 측정으로 처리 시간을 줄임(D50). ⑤ 회원 모바일 웹(D40·D41), RFP 재대조, 중간보고서(10-23). 주차별로 무엇을 했는지는 1~6주차 발표자료. 중간보고서의 "다음 계획" 셋의 결과는 Ⅶ장 첫 장.'))

add('after-features', content('after-features', 'Ⅵ. 진행 경과 · 중간보고 뒤 — 기능', '계약을 끝까지, 화면은 단계를 줄였습니다',
    '<div style="display:flex; gap:28px; justify-content:center">'
    + frame(IMG['uxQuick'], '대시보드 — 처리 대기 칸, 숫자 카드, 지점 카드와 월별 운영 실적 차트', '대시보드 · 처리 대기', 720, 450)
    + frame(IMG['chartHq'], '본사 대시보드의 전사 운영 실적 — 월별 막대 차트와 지점별 매출 비교', '대시보드 · 전사 운영 실적', 720, 450)
    + '</div>'
    + '<div style="display:flex; gap:16px">'
    + card(label('계약') + p('등록 · 갱신 · 정정 · 회차 · 계약서 · 해지 합의서 · 보존(D68~D71) · 갱신 리포트', 24, INK), 'flex:1')
    + card(label('사용감') + p('처리 대기 · 바로 가기 · 단계 줄이기(D72~D75), 좁은 화면', 24, INK), 'flex:1')
    + card(label('회원 앱') + p('앱에서 PT 구매 → 남은 횟수 바로 반영(ADR-RSV-09)', 24, INK), 'flex:1')
    + card(label('문서') + p('자원 · 문서에 파일 올리기 · 열람 기록(ADR-RES-05)', 24, INK), 'flex:1')
    + '</div>',
    '중간보고 뒤 기능. 10주차: 계약 관리를 끝까지 — 지점 등록·갱신·정정(D68), 계약 회차·계약서·해지 합의서(D69), 동시성(D70), 계약 파일 보존(D71). 11주차: 사용감 — 대시보드 처리 대기·바로 가기, 자주 하는 작업의 단계 줄이기(D72~D75), 운영 실적 차트(캡처), 문서 파일(ADR-RES-05). 12주차: 계약 갱신 리포트. 13주차: 회원 앱 PT 구매 흐름(ADR-RSV-09). 캡처는 11주차(11-09).',
    new=True))

add('after-quality', content('after-quality', 'Ⅵ. 진행 경과 · 중간보고 뒤 — 검증', '검증의 빈칸을 메우고, 충족률을 세는 법을 정리했습니다',
    '<div style="display:flex; gap:44px; align-items:center">'
    + '<div style="display:flex; gap:20px">'
    + frame(IMG['narrowB'], '좁은 창의 예약 관리 — 고치기 전, 표의 글자가 세로로 꺾인다', '800px · 전', 400, 450)
    + frame(IMG['narrowA'], '좁은 창의 예약 관리 — 고친 뒤, 표가 한 줄씩 읽힌다', '800px · 뒤', 400, 450)
    + '</div>'
    + '<div style="flex:1; display:flex; flex-direction:column; gap:18px">'
    + point('01', '검증 공백 보강', '테스트가 없던 규칙을 찾아 채움 — 비정상 접근 · 동시성')
    + point('02', '좁은 화면', '800px에서 가로 넘침 · 꺾인 글자를 화면 테스트가 잡는다')
    + point('03', '운영 부하 재측정', '10월과 같은 조건 + 새 화면 조회로 다시')
    + point('04', '충족률 세는 법', '81% → 95% → 100% — 숫자가 아니라 <b>분모</b>가 바뀌었다(D76 · D82)')
    + '</div></div>',
    '중간보고 뒤 검증과 정리. 12주차: 검증 공백 점검 — 도메인 규칙 중 테스트가 없던 것을 채우고(비정상 접근 log/232 등), 800px 폭에서 가로 넘침·꺾인 글자를 화면 자동 테스트로 검사(캡처는 예약 관리 전·뒤). 13주차: 운영 부하 재측정(log/239). 충족률 경위: 10월에는 72조항 전부를 분모로 58/72 = 81%, 11-09 해당 없음을 분모에서 빼고(D76) 59/62 = 95%, 11-23 근거 자료가 없어 일부러 하지 않은 분석 3건도 빼고 N7-3을 조정으로(D82) 59/59 = 100%. 구현이 늘어난 것은 1조항뿐이고 나머지는 세는 법을 밝힌 것이라, 100%를 말할 때는 분모를 함께 적는다.',
    new=True))

add('after-final', content('after-final', 'Ⅵ. 진행 경과 · 최종 발표와 제출', '최종 발표는 운영 서버에서 세 사이클을 직접 돌렸습니다',
    '<div style="display:flex; gap:20px; align-items:stretch">'
    + card(label('사람', AMBER) + h3('파견 → 휴가 → 승인', 30) + p('본사가 직원을 파견하고, 직원이 휴가를 신청하고, 지점 관리자가 신청자를 보고 승인', 24), 'flex:1')
    + card(label('회원', GREEN) + h3('예약 → 결제 → 체크인', 30) + p('회원이 앱에서 예약 · 모의 결제, 지점이 체크인, 시간표 정원이 찬다', 24), 'flex:1')
    + card(label('계약') + h3('송파점 갱신 → 해지', 30) + p('만료된 송파점을 새 계약서로 갱신하고, 해지 합의서를 올려 종료 — 신규 등록이 막힌다', 24), 'flex:1')
    + '</div>'
    + '<div style="display:flex; gap:20px; align-items:stretch">'
    + card(label('리허설에서 고친 것') + p('체크인 뒤 취소 버튼 · 체크인한 회차 정원 · 휴가 승인함 신청자 · 배포 직후 장애(D83)', 25, INK), 'flex:1')
    + card(label('제출 묶음') + p('최종 보고서 · 증빙자료 · 주차별 발표자료(1~6 · 중간보고서 · 10~14) · 산출물 8종', 25, INK), 'flex:1')
    + '</div>',
    '14주차 최종 발표(log/258). 시연은 겹치지 않는 세 사이클로 짰다 — 사람(파견·휴가·승인), 회원(예약·결제·체크인), 계약(송파점 갱신 → 해지 합의서 → 종료). 계약 문서는 시연용으로 미리 만든 PDF(증빙자료 14주차_시연에_쓴_문서). 11-30 리허설에서 찾은 문제를 고치고 배포 DB를 다시 얹었다(log/259). 제출 묶음은 scripts/deliverables/pack-final.mjs로 조립한다.',
    new=True))

# ════════ Ⅶ. 마무리 ════════
promise = lambda t, res, d, c, s: (f'<div style="display:flex; align-items:center; gap:28px; padding:26px 30px; background:{CARDBG}; border:1px solid {LINE}; border-radius:14px; {SHADOW}">'
                                   f'<p style="font-family:{HEADF}; font-size:32px; font-weight:700; color:{INK}; width:420px; flex-shrink:0">{t}</p>'
                                   f'<div style="width:220px; flex-shrink:0; display:flex">{pill(res, c, s)}</div>{p(d, 25, INK, "flex:1")}</div>')
add('end-promises', content('end-promises', 'Ⅶ. 마무리 · 약속한 것의 결과', '중간보고에서 약속한 세 가지는 이렇게 닫았습니다',
    promise('사용감 확보', '했다', '처리 대기 · 바로 가기 · 단계 줄이기, 좁은 화면, 회원 앱 확인 창 — 작업 단계 측정 20건으로 확인', GREEN, GREEN_S)
    + promise('계약서 OCR · AI 검토', '하지 않기로', '입력 부담이 작고 자동 추출이 검토를 대충 하게 만든다 — 본사가 보고 입력(D69)', AMBER, AMBER_S)
    + promise('회원 앱 형태 재검토', '모바일 웹 유지', '설치 가능한 모바일 웹으로 충분 — 네이티브 앱은 만들지 않음(D77)', NAVY, NAVY_S),
    '중간보고서의 "다음 계획" 세 가지의 결과. ① 사용감: 11주차에 대시보드 처리 대기·바로 가기와 작업 단계 줄이기(D72~D75), 12주차 좁은 화면, 13주차 회원 앱 확인 창. 작업 단계 측정(npm run steps, 20건)으로 전·뒤 단계 수를 셌다. ② 계약서 OCR·AI: 검토했고 적용하지 않기로 결정(D69) — 계약서는 지점당 하나, 몇 년에 한 번, 입력 칸 셋. ③ 회원 앱 형태: 모바일 웹(PWA) 유지(D77).',
    new=True))

add('end-gap', content('end-gap', 'Ⅶ. 마무리 · 바꾼 것과 한계', '방식을 바꾼 것 7개, 하지 않은 것 3개, 그리고 한계',
    '<div style="display:flex; gap:24px; align-items:stretch">'
    + card(label('방식을 바꾼 것 · 조정 7') + p('모의 결제 · 혼잡도 현장 입력 · CPU 대신 처리 시간 · 위치 지도 → 경로 표시 · PG 연계는 문서 확인 · 앱 → 관리자 웹 + 회원 웹 · 작업계획서 → 설계서', 25, INK), 'flex:1.2')
    + card(label('하지 않은 것 · 의도적 제외 3', GRAY) + p('유사 기업 시스템 분석 · 유사기업 매뉴얼 분석 · 도입 기대효과 분석 — 근거 자료 없이 쓰면 지어낸 값', 25, INK), 'flex:1')
    + '</div>'
    + card(label('한계 — 알고 남긴 것', RED)
           + '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px 36px">'
           + p('· <b>실운영은 하지 않았다</b> — 실제 결제 호출 · 위탁계약 서명 · 검수(D67)', 25, INK)
           + p('· 10월의 순간 몰림 거절 원인은 미확인 — 재현 안 됨', 25, INK)
           + p('· 계약서 <b>내용</b>은 사람이 확인 — 시스템은 파일 유무만', 25, INK)
           + p('· 화면 자동 테스트는 핵심 경로 36건 — 나머지는 수동 점검', 25, INK)
           + '</div>'),
    '바꾼 것(조정 7): F6-1 모의 결제, F8-2 혼잡도 현장 인원 직원 입력, F10-1 CPU 대신 처리 시간, N6-3 위치 지도를 경로 표시로, N7-3 PG 연계는 문서 확인, P1 앱 하나 대신 관리자 웹 + 회원 웹, P3 작업계획서 대신 아키텍처 설계서. 의도적 제외 3: T2-1·P2-2·P2-3. 한계: 실운영을 하지 않아(D67) 실제 결제 호출·업무위탁 계약 서명·검수와 도입은 없다. 10월 측정의 순간 몰림 거절은 11월에 재현되지 않았지만 원인은 모른다. 계약서 내용 검증은 사람 몫이고, 종료 지점 회원 처리는 해지 합의서 조항으로 정한다는 전제다. 화면 자동 테스트 밖의 동작(직원 수정·퇴사 화면, 회원 웹 날짜 띠, 계약 파일 이관·정리)은 lint·빌드와 수동 점검까지.'))

lcard = lambda k, t, d, c=NAVY: card(label(k, c) + h3(t, 30) + p(d, 24), 'flex:1')
add('end-learned', content('end-learned', 'Ⅶ. 마무리 · 배운 것', '배운 것 — 도메인, 실무, 그리고 기록',
    '<div style="display:flex; gap:20px; align-items:stretch">'
    + lcard('도메인', '지점은 매장이 아니라 계약', '계약 → 운영 → 운영 기록 → 계약의 순환을 이해하자 데이터 모양(회차 · 파견)과 규칙(종료 차단)이 저절로 정해졌다')
    + lcard('실무', '규칙은 구조와 테스트로', '격리를 한 곳에 모으고, 동시 요청은 잠그는 순서로, 안정성은 운영 서버를 직접 재서 확인했다', GREEN)
    + lcard('운영', '배포가 끝이 아니다', '헬스체크가 통과해도 장애는 난다 — 경보 · 로그 · 복구 절차 · 재발 방지까지가 한 묶음', AMBER)
    + '</div>'
    + bridge('기록의 쓸모 — 왜 그렇게 했는지(ADR · D번호 · 주간 로그)가 남아 있어, 틀린 짐작을 되돌리고 분모를 다시 세는 일이 가능했다', NAVY, NAVY_S, 'Book'),
    '배운 것. 도메인: 위탁운영 사업에서 지점은 계약이라는 것을 받아들이자 엔티티(ContractRound·StaffAssignment)와 불변식(종료 차단·인사 권한 분리)이 거기서 나왔다. 실무: 지점 격리를 전역 가드 한 곳으로(D46), 동시성을 잠금 순서로(D70), 성능을 운영 측정으로(D50·log/239). 운영: 11-30 장애에서 첫 두 짐작(풀 크기, DB 재시작)이 틀렸고 로그와 DB 상태를 보고 원인을 좁혔다. 기록: 결정마다 근거와 대체 관계를 남긴 덕분에 충족률 분모를 바꿀 때도, 장애를 복구할 때도 무엇을 왜 했는지 되짚을 수 있었다.'))

add('ai-method', content('ai-method', 'Ⅶ. 마무리 · AI와 함께 개발한 방식', '방향은 사람이 정하고, AI는 근거를 밝히고 구현하고 기록했습니다',
    '<div style="display:flex; gap:14px; align-items:stretch">'
    + ''.join(f'{ARROW if i else ""}<div style="flex:1; display:flex; flex-direction:column; gap:8px; padding:22px; background:{CARDBG}; border:2px solid {LINE2}; border-radius:14px">{mono(n)}{h3(t, 28)}{p(d, 23)}</div>'
              for i, (n, t, d) in enumerate([('1', '근거 인용', '구현 전에 어느 ADR · D번호에 근거하는지 밝힌다'), ('2', '구현', 'AI가 코드 · 테스트를 쓴다'),
                                              ('3', '자동 검사', '커밋 전 검사 · CI · 문서 검사기'), ('4', '기록', '진행 로그 · 결정 파일 · 상태 문서')]))
    + '</div>'
    + '<div style="display:flex; gap:20px; align-items:stretch">'
    + card(label('사람이 정한 것') + p('범위(실운영 안 함 · 의도적 제외) · 스키마와 인증 · 배포 DB 쓰기 · 병합 · 트랜잭션 모드 불채택 같은 운영 판단', 25, INK), 'flex:1')
    + card(label('AI가 한 것', GREEN) + p('대안 비교와 근거 정리 · 구현과 테스트 · 장애 원인 좁히기 · 문서와 산출물 생성기', 25, INK), 'flex:1')
    + '</div>',
    'AI 활용 방식. 구현은 Claude Code가 하고, 사용자는 diff를 매번 보지 않고 근거(ADR·D번호)와 기록으로 방향을 잡는다(CLAUDE.md의 구현 작업 원칙 — 구현 전 근거 인용, 구현 후 기록, 커밋 메시지에 근거 ID). 자동 검사(lint·빌드·jest·doc-check)가 커밋마다 돌아 AI의 실수를 막는다. 스키마·인증·배포 DB 쓰기·의도적 범위 제외의 구현은 사용자 승인이 필요하다. 상위 목표는 AI 활용·실무 노하우와 도메인 지식을 빠르게 익히는 것(D53).'))

role = lambda t, c, steps: card(h3(t, 30, c) + ''.join(f'<p style="font-size:25px; color:{INK}"><b>{i}</b>&#160; {s}</p>' for i, s in enumerate(steps, 1)), 'flex:1')
add('demo', content('demo', 'Ⅶ. 마무리 · 직접 써 보기', '로그인 화면의 데모 계정 버튼만 누르면 들어갑니다',
    card('<div style="display:flex; flex-direction:column; gap:10px">'
         + f'<div style="display:flex; gap:20px; align-items:center">{label("관리자 웹")}<p style="font-family:{MONOF}; font-size:28px; font-weight:600; color:{INK}">https://sports-erp-api-gateway.01-beauty-minimal.workers.dev</p></div>'
         + f'<div style="display:flex; gap:20px; align-items:center">{label("회원 앱", GREEN)}<p style="font-family:{MONOF}; font-size:28px; font-weight:600; color:{INK}">같은 주소 뒤에 /m/ — 휴대폰에서</p></div></div>')
    + '<div style="display:flex; gap:20px; align-items:stretch">'
    + role('본사', NAVY, ['대시보드 처리 대기', '마포점 → 계약 갱신 리포트', '권한 관리'])
    + role('지점 관리자', AMBER, ['예약 관리 · 주간 시간표', '근태관리 · 휴가 승인함', '노원점(종료)은 신규 차단'])
    + role('직원', AMBER, ['출근 찍기', '업무일지 쓰기', '휴가 신청'])
    + role('회원', GREEN, ['예약하기 → 모의 결제', '내 예약 · 취소', '홈 혼잡도 · 내 PT'])
    + '</div>',
    '직접 써 보기. 운영 서버(배포본)에 시연 데이터가 들어 있다 — 계약 상태별 5개 지점(서초·강남 정상, 마포 갱신 임박, 송파 만료, 노원 종료). 로그인 화면의 데모 계정 버튼으로 역할별로 들어간다. 결제는 모의 결제라 실제 청구가 없다. 무료 요금제라 처음 접속은 몇 초 걸릴 수 있다. 최종 시연에서 송파점은 종료했다 — 다시 얹기 전까지는 종료 상태다.',
    footer='무료 요금제 — 첫 접속은 몇 초 걸릴 수 있다 · 결제는 모의 결제(실제 청구 없음)'))

# ── 쓰기 ──
os.makedirs(os.path.join(OUT, 'project', 'slides'), exist_ok=True)
for sid, html in S:
    assert html.count('<section') == 1 and f'id="{sid}"' in html, sid
    assert '<div' in html or sid == 'cover'
    with open(os.path.join(OUT, 'project', 'slides', f'{sid}.html'), 'w', encoding='utf-8') as f:
        f.write(html)
with open(os.path.join(OUT, 'project', 'deck.css'), 'w', encoding='utf-8') as f:
    f.write('/* 최종 보고서 덱 — 슬라이드는 인라인 스타일(4-0 §4, 중간보고서 · 14주차와 같은 언어). */\nsection { box-sizing: border-box; }\n')
order = [sid for sid, _ in S]
deck = {
    'v': 5,
    'createdOnFiles': {'v': 1, 'at': os.environ.get('DECK_CREATED_AT', '2026-12-08T00:46:56Z')},
    'lists': 'css',
    'format': {'v': 1, 'shared': ['project/deck.css']},
    'title': '스포이즘 ERP 최종보고서',
    'order': order,
    'sections': {
        'intro': {'description': 'Ⅰ 들어가며 — 표지, 한 장 요약', 'start': 'cover'},
        'context': {'description': 'Ⅱ 맥락 — 사업 구조, 만든 것, 맞물림 지도, 본사·지점·회원의 하루', 'start': 'ctx-business'},
        'design': {'description': 'Ⅲ 설계 — 규칙 셋, 계약 문서, 동시 요청, 권한과 시스템', 'start': 'arch-rules'},
        'rfp': {'description': 'Ⅳ RFP 이행 — 판정 방법과 영역별 요약', 'start': 'rfp-count'},
        'verify': {'description': 'Ⅴ 확인 — 자동 테스트, 운영 부하, 써 보며 고친 것, 장애 대응', 'start': 'verify-tests'},
        'progress': {'description': 'Ⅵ 진행 경과 — 타임라인, 중간보고까지, 중간보고 뒤', 'start': 'prog-timeline'},
        'closing': {'description': 'Ⅶ 마무리 — 약속한 것, 한계, 배운 것, AI 방식, 직접 써 보기', 'start': 'end-promises'},
    },
    'faces': {
        'gothic-a1': {'family': 'Gothic A1', 'href': 'https://fonts.googleapis.com/css2?family=Gothic+A1:wght@400;500;700;800;900&display=swap'},
        'noto-sans-kr': {'family': 'Noto Sans KR', 'href': 'https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&display=swap'},
        'jetbrains-mono': {'family': 'JetBrains Mono', 'href': 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap'},
    },
    'designSystems': [],
}
with open(os.path.join(OUT, 'project', 'deck.json'), 'w', encoding='utf-8') as f:
    json.dump(deck, f, ensure_ascii=False, indent=2)
print(len(order), 'slides')
