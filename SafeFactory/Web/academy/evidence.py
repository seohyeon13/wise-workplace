"""Read-only public sources for completed actions. No account data leaves Django."""
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from html import unescape
from http.client import HTTPSConnection, HTTPException
import json
import re
import ssl
from threading import RLock
from urllib.parse import unquote, urlencode

import certifi
from django.conf import settings
from django.core.cache import cache

LAW_IDS = {'산업안전보건법': '001766', '산업안전보건기준에 관한 규칙': '007363'}
# Search the bulletin by equipment, then verify the actual board number.
# SIF is an independent collection. Require both topic and accident mechanism.
# case: (bulletin keyword, SIF keyword, related hazards, extra ranking terms)
SEARCH = {
    's01': ('프레스', '프레스', '끼임 끼이 끼어 끼여 협착 끼였', '금형 스크랩 제거 정비 청소 슬라이드'),
    's02': ('컨베이어', '컨베이어', '끼임 끼이 끼어 끼여 협착 끼였 말려', '청소 이물 풀리'),
    's03': ('지게차', '지게차', '충돌 부딪 치여', '후진 보행 통로 이동'),
    's04': ('작업발판', '작업발판', '떨어져 떨어짐 추락', '난간 분쇄 단부'),
    's05': ('개구부', '개구부', '떨어 추락', '덮개 배관 이동'),
    's06': ('천장조명', '사다리', '떨어 추락', '조명 천장 전등 설치'),
    's07': ('희석제', '화재', '인화성 유기용제 희석제 세척액', '세척 접착 증기 정전기'),
    's08': ('화학물질', '화상', '노출 접촉 비산', '충전 용기 주입 약품 누출'),
    's09': ('수변전실', '수변전실', '감전 전격', '점검 정비 차단기'),
    's10': ('하적단', '적재', '깔림 깔려 무너 붕괴 넘어', '포대 곡물 톤백'),
    's11': ('공드럼통', '드럼통', '폭발 화재', '용단 절단 절삭 잔류'),
    's12': ('분쇄기', '감전', '누전', '접촉 설비 분쇄기 접지'),
    's13': ('배관', '질식', '질식 산소결핍', '내부 배관 밀폐공간 가스'),
    's14': ('선반', '선반', '말림 말려 끼임 끼이 감겨', '연마 사포 회전'),
    's15': ('롤러기', '롤러', '끼임 끼이 협착 말려', '표면 청소 이물'),
    's16': ('태양광', '태양광', '떨어 추락', '지붕 설치 채광창'),
    's17': ('인양물', '크레인', '파단 이탈 낙하 떨어지는', '인양 천장 줄걸이 로프'),
    's18': ('코일', '코일', '깔림 깔려 무너 넘어', '장착 설비 운반'),
    's19': ('분진폭발', '분진폭발', '폭발', '청소 사일로 분말'),
    's20': ('신너', '화재', '신너 시너 난로 희석제', '난방 연료 난로'),
    's21': ('용접기', '용접기', '감전 누전', '단자 전원 분리 전격'),
    's22': ('고압세척기', '감전', '누전 세척 물기 습윤', '세척기 청소 고압'),
    's23': ('화학설비', '화상', '고온 증기 응축수 열수 스팀', '배관 밸브 탱크'),
    's24': ('이산화탄소', '질식', '이산화탄소 CO2 CO₂', '소화 선박 방출'),
}

_TLS = ssl.create_default_context(cafile=certifi.where())
_POOL = ThreadPoolExecutor(max_workers=6, thread_name_prefix='public-data')
_LOCK = RLock()
_PENDING = {}
CACHE_SECONDS = 300
ROW_LIMIT = 100
MAX_BYTES = 1_500_000


def _get(host, path, params):
    # Fixed TLS hosts only. Do not follow redirects or log URLs containing credentials.
    conn = HTTPSConnection(host, timeout=3.5, context=_TLS)
    try:
        conn.request('GET', path + '?' + urlencode(params), headers={'Accept': 'application/json'})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError('public data request failed')
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError('public data response too large')
        return json.loads(raw.decode('utf-8-sig'))
    finally:
        conn.close()


def _many(value):
    if value is None or value == '':
        return []
    return value if isinstance(value, list) else [value]


def _text(value):
    if not isinstance(value, str):
        return ''
    value = re.sub(r'<br\s*/?>', '\n', unescape(value), flags=re.I)
    return re.sub(r'</?[a-zA-Z][^>]*>', '', value).strip()


def _provisions(unit, depth=0):
    field = ('조문', '항', '호', '목')[depth]
    for line in _many(unit.get(field+'내용')):
        if text := _text(line):
            yield text
    if depth < 3:
        for child in _many(unit.get(('항','호','목')[depth])):
            yield from _provisions(child, depth+1)


def _law(name, jo):
    law_id = LAW_IDS[name]
    result = _get('www.law.go.kr', '/DRF/lawService.do', dict(
        OC=settings.LAW_OC, target='eflaw', type='JSON', ID=law_id, JO=jo))
    law = result['법령']
    info = law['기본정보']
    if str(info['법령ID']).zfill(6) != law_id or info['법령명_한글'] != name:
        return None
    for row in _many(law.get('조문', {}).get('조문단위')):
        number = int(row['조문번호'])
        branch = int(row.get('조문가지번호') or 0)
        if row.get('조문여부') != '조문' or f'{number:04d}{branch:02d}' != jo:
            continue
        lines = list(_provisions(row))
        if not lines:
            return None
        date = str(info.get('시행일자', ''))
        return dict(lines=lines, effective=f'{date[:4]}.{date[4:6]}.{date[6:]}' if re.fullmatch(r'\d{8}',date) else '')
    return None


def _rows(path, api_id, page=1, **filters):
    params = dict(serviceKey=unquote(settings.DATA_GO_KR_SERVICE_KEY), callApiId=api_id,
                  pageNo=page, numOfRows=ROW_LIMIT, **filters)
    result = _get('apis.data.go.kr', '/B552468/' + path, params)
    if result['header']['resultCode'] != '00':
        raise ValueError('public data rejected request')
    body = result['body']
    rows = _many((body.get('items') or {}).get('item'))
    return rows, int(body.get('totalCount') or len(rows))


def _accident(term, board):
    for page in range(1, 4):
        rows, total = _rows('disaster_api02/getdisaster_api02', 1060, page,
                            business='제조업', keyword=term)
        for row in rows:
            if row.get('boardno') != board or row.get('business') != '제조업':
                continue
            overview = _text(row.get('contents'))
            if overview:
                return dict(board=board, title=_text(row.get('keyword')), overview=overview)
        if not rows or total <= page * ROW_LIMIT:
            break
    return None


def _similar(term, hazards, hints):
    rows, _ = _rows('sifArchive/view', 1170, cateSeCd=1, disasterOverview=term)
    best = None
    best_score = -1
    for row in rows:
        overview = _text(row.get('disasterOverview'))
        factor = _text(row.get('disasterFactor'))
        prevention = _text(row.get('dcrsCntrplnCn'))
        subject = re.sub(r'\s+', '', overview + _text(row.get('orgtNm')) + _text(row.get('situation')))
        if not (overview and prevention and term in subject and any(word in subject for word in hazards.split())):
            continue
        score = sum(2 for word in hints.split() if word in subject)
        score += 3 if term in _text(row.get('orgtNm')) else 0
        score += int(row.get('sifLclsfNm') == '제조업')
        if score > best_score:
            best_score = score
            best = dict(term=term, overview=overview, factor=factor, prevention=prevention)
    return best


def _fetch(key, fn, args):
    try:
        data = fn(*args)
        if data:
            # Do not reflect credentials even if an upstream service echoes a query.
            payload = json.dumps(data, ensure_ascii=False)
            if any(s and s in payload for s in (settings.LAW_OC, settings.DATA_GO_KR_SERVICE_KEY,
                                                unquote(settings.DATA_GO_KR_SERVICE_KEY))):
                raise ValueError('unexpected response')
        result = dict(state='live' if data else 'empty', data=data,
                      checkedAt=datetime.now(timezone.utc).isoformat(timespec='seconds'))
        cache.set(key, result, CACHE_SECONDS if data else 60)
    except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError, RecursionError, OverflowError):
        # Keep each source independent. Exceptions can include the original URL.
        result = dict(state='unavailable')
        cache.set(key, result, 10)
    return result


def _enqueue(output, jobs, key, enabled, fn, *args):
    if settings.PUBLIC_DATA_OFFLINE or not enabled:
        output['state'] = 'offline' if settings.PUBLIC_DATA_OFFLINE else 'missing'
        return
    key = 'evidence:v1:' + key
    with _LOCK:
        stored = cache.get(key)
        if stored is not None:
            output.update(stored)
            if stored['state'] == 'live':
                output['state'] = 'cached'
            return
        if key not in _PENDING:
            future = _POOL.submit(_fetch, key, fn, args)
            _PENDING[key] = future

            def done(_):
                with _LOCK:
                    _PENDING.pop(key, None)

            future.add_done_callback(done)
        else:
            future = _PENDING[key]
    jobs.append((output, future))


def lookup(case, refs):
    """Search only curriculum-specified sources. The cache contains public text only."""
    jobs = []
    laws = []
    seen = set()
    for ref in refs:
        name = ref['org']
        match = re.search(r'제(\d+)조(?:의(\d+))?', ref['short'])
        if name not in LAW_IDS or not match:
            continue
        jo = f'{int(match[1]):04d}{int(match[2] or 0):02d}'
        key = LAW_IDS[name] + ':' + jo
        if key in seen:
            continue
        seen.add(key)
        item = dict(name=name, article=match[0])
        laws.append(item)
        _enqueue(item, jobs, key, settings.LAW_OC, _law, name, jo)
    accident, sif = {}, {}
    keywords = SEARCH.get(case['id'])
    if keywords:
        term, topic, hazards, hints = keywords
        service = settings.DATA_GO_KR_SERVICE_KEY
        _enqueue(accident, jobs, 'accident:'+case['id'], service, _accident, term, case['reference'])
        _enqueue(sif, jobs, 'sif:'+case['id'], service, _similar, topic, hazards, hints)
    else:
        accident['state'] = sif['state'] = 'empty'
    finished, _ = wait([future for _, future in jobs], timeout=5)
    for item, future in jobs:
        item.update(future.result() if future in finished else dict(state='unavailable'))
    return dict(laws=laws, accident=accident, sif=sif)
