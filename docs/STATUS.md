# STATUS — 지금 상태와 다음 할 일

> **세션 시작점.** 이 파일은 "지금"만 담고 세션을 마칠 때마다 **덮어쓴다**(80줄 상한, `scripts/doc-check.mjs`). 끝난 일은 지우고 경위는 [log/](log/README.md)로 보낸다.
> 마지막 갱신: 2026-12-06 · 최종 제출 준비 — 문서·디렉토리 정리([log/260](log/2026-W49.md#260)). 그 앞: 리허설 뒤 배포 DB 재시드·풀러 초기화([log/259](log/2026-W48.md#259)), 최종 시연 구성 확정·덱 13장([log/258](log/2026-W48.md#258)), 휴가 승인함 신청자([log/257](log/2026-W48.md#257)), 세션 풀러 자리 고갈 대책([D83](decisions/D83.md), log/256), 체크인 예약도 자리 차지([ADR-RSV-10](domains/예약및결제.md), log/255). 그 이전 경위는 [log/README](log/README.md) 인덱스에서 찾는다.

## 현재 상태

| 영역 | 상태 | 근거 |
|---|---|---|
| 방향 | **실운영은 하지 않는다**(2026-10-22, 사용자). 실운영이 있어야 끝나는 RFP 부분 3조항(PG 실제 호출 N7-3 · 업무위탁 계약서 N8-2 · 검수·도입 T3-2)과 순간 몰림 거절 원인 확인은 범위 밖. 키오스크 제외 | [D67](decisions/D67.md) |
| 진행률 | **전체 약 95%**(2026-12-08) — 기능 100% · 검증 100% · 산출물 100% · 발표·제출 94%(최종 발표 마침, 최종 보고서 덱 완성) · 운영·마무리 60%의 가중 평균(log/260). 남은 것: 최종 제출 폴더 조립(제출 조건 확정 뒤), 원격 브랜치 정리, main 병합. 항목별 판정은 [진행률](reference/진행률.md) | [D80](decisions/D80.md) |
| RFP | 72조항 중 구현+조정 59/59(**100%**) — 분모는 조항 수에서 해당 없음 10개·의도적 제외 3개(T2-1·P2-2·P2-3)를 뺀 값(D82, 2026-11-23 — D76 방식 59/62 = 95%, 조항 수 전부 59/72 = 82%). 100%를 말할 때는 분모 설명을 함께. N7-3(PG 연계 확인)은 문서 확인으로 조정. 판정 원천은 [요구사항추적표](reference/요구사항추적표.md) §3 — 요구사항 정의서·RFP 이행 증빙·제안서·아키텍처 설계서는 11-23 재생성 | [D82](decisions/D82.md) |
| 도메인 9개 | 문서화·핵심 ADR 구현 완료. 도메인별 검증 범위는 각 도메인 문서 §11 | `domains/` |
| 데이터 | 전 도메인 Prisma(Supabase Postgres, 36개 테이블, 배포 DB도 같음 — 문서 파일 칸 2026-11-08 적용, log/207) — `MockDataService` 삭제 | [D36](decisions/D36.md) |
| api 호스팅 | **AWS Lambda(서울) 운영 중**, Worker origin = Function URL(별칭 `live`). 배포는 `dev` push 또는 Actions 수동 실행(OIDC, 헬스체크 실패 시 이전 버전). 운영 실측 W 약 40ms, 과부하 실제 처리 약 80~90 rps(D50). 동시 실행 상한 10·1,024MB(D42), DB는 Session pooler 5432(D49), Pool Size 30·배포 때 옛 버전 삭제(D83 — 배포 직후 세션 풀러 자리 고갈). NestJS 11(D65) | [D37](decisions/D37.md), [D50](decisions/D50.md) |
| 웹·엣지 | Cloudflare Worker(정적 자산 + 프록시 + 로그인 rate limit). 관리자 웹은 직원 계정만(D66), 회원 기능은 `apps/member-web`(`/m/`, PWA — D41·D45). 마지막 Worker 재배포 2026-11-30(사용자 — `dev` #170까지: 회원 내 예약 새로 받기 log/254, 휴가 승인함 신청자 log/257, 운영에서 신청자 열 확인) | [D25](decisions/D25.md), [D66](decisions/D66.md) |
| 규칙의 자리 | 지점 격리 = 전역 `BranchScopeGuard`(D46), 세부 권한 = 전역 `PermissionGuard`(D60), 계약 종료 = 쓰기 트랜잭션 안 지점 행 공유 락(D70), 종료 전이 시 파견 종료(ADR-STF-07·08), 종료 확정은 해지 합의서 필요(D69). 계약 정보 = 계약 회차(`ContractRound`, D69). 변경 이력 20종(D44·D47·D52·ADR-STF-09·D60 권한·D68 지점 등록·계약 3종·D69 계약 파일 3종·D71 실물 이관·정리·ADR-RES-05 문서 열람), 혼잡도 = 진행 중 강습 예약 + 현장 입력(ADR-FAC-05) | [D46](decisions/D46.md), [D60](decisions/D60.md) |
| 검증 | API jest 62개 파일 682건(실DB, 2026-11-30, 비정상 접근 log/232·ADR-RSV-10·신청자 포함 — 기준·고밀도 템플릿 둘 — D58), 운영 Lambda k6 부하·스트레스·회복 통과(2026-11-22, log/239 — 50 rps p95 약 69ms·거절 0, 과부하 실제 처리 약 99 rps, 30초 안 회복), 화면 자동 테스트 36건(D59, CI만 — 800px 폭 가로 넘침·꺾인 글자 검사 포함), 그 밖 화면은 lint·빌드와 시연 데이터 점검(log/125~130). 작업 단계 측정 20건(`npm run steps --workspace=e2e`, CI 아님 — log/198) | [D59](decisions/D59.md) |
| 시연 데이터 | 계약 상태별 5곳(서초·강남 정상, 마포 갱신 임박, 송파 만료, 노원 종료). `npm run seed:demo`가 실행일 기준 지난 90일·앞으로 3주를 얹는다(회원 211명 등). 배포 DB도 같은 데이터(**2026-11-30 재시드**, log/259 — 앞으로 회차 12-19까지, 사용자가 올린 계약서 4·교육자료 글 보존) | [D58](decisions/D58.md) |
| 산출물 | 요구사항·데이터 정의서(Excel), 기업 분석·제안서·아키텍처 설계서·사용자 매뉴얼·진행 보고서 5부(Word), 교육 자료(PDF), RFP 이행 증빙(PDF) — **2026-11-14 재생성**(아키텍처 설계서는 2026-12-08 다시 — D83·11-22 재측정)(ADR-RSV-09·D68~D80까지, 캡처 51장 새로). `scripts/deliverables/`로 재생성 | [log/227](log/2026-W46.md#227) |
| 발표 | **최종 발표 마침**(사용자, 2026-12-06). 덱 13장(https://claude.ai/artifact/DHahy8x9CNFNsGn5m8qMhB — 게시본이 원본, `presentation/assets/4-11_최종발표/deck-source/deck-out/`은 사본), 구성안·시연 흐름 [4-11](presentation/4-11_최종발표_슬라이드구성.md) | [log/258](log/2026-W48.md#258) |
| 중간 제출 | 중간보고서 덱 55장(https://claude.ai/artifact/M2NBGeZcaBdTgkT1msjwQb, 생성기 `presentation/assets/4-7_중간발표/deck-source/viz/deck47.js`), RFP 이행 증빙(https://claude.ai/artifact/K1RjzzmZN4Er8tiKitEZ4e), 제출 폴더 조립 `node scripts/deliverables/pack-midterm.mjs` → `중간제출/`(저장소 밖) | [D67](decisions/D67.md), [log/178](log/2026-W43.md#178), [log/179](log/2026-W43.md#179) |
| 저장소 | `dev` = 주 개발·배포 브랜치, `main` = 완성본(완료 시 병합). 작업은 임시 브랜치 → `dev` PR → CI → 병합(작업 브랜치에 병합 흔적이 있어 squash) → 브랜치 삭제. 배포 DB 마이그레이션은 워크플로가 돌리지 않는다 — 스키마 변경 PR은 **병합 전에** Supabase에 적용(승인) | [D39](decisions/D39.md) |
| 결정 방식 | 상위 목표 = 실무 노하우·도메인 지식 습득이 먼저, 포트폴리오 품질은 그다음. 결정마다 전역 가드레일 9절 — 시험 적용 중 | [D53](decisions/D53.md) |

## 다음 할 일 — 최종 제출 (제출 조건은 아직 안 나옴)

1. **최종 보고서**(읽는 슬라이드 덱 30장, 중간보고서와 같은 형식): 1차본 게시 https://claude.ai/artifact/QVicH2JbhRqNLSaysy3p46 (2026-12-08, 구성안 [4-12](presentation/4-12_최종보고서_슬라이드구성.md), 생성기 `presentation/assets/4-12_최종보고서/deck-source/viz/deck412.py`) — 사용자 검토 뒤 PDF로 내보내 `01_최종보고서/`에.
2. **최종 제출 폴더**: `node scripts/deliverables/pack-final.mjs` → `./최종제출/`(네 폴더 — 최종 보고서·증빙자료·주차별 발표자료(14주차 = 최종 발표 포함)·산출물, log/260). `--midterm <중간제출 폴더>`면 1~6주차·중간보고서 PDF를 가져온다 — 사용자가 채울 것: 최종 보고서와 10~14주차 덱 다섯 개를 PDF로 내보내 01·03에 넣기(파일 이름은 안내 파일). 산출물을 다시 만들면 `--outputs-only`. 산출물 8종은 11-14·11-23 재생성본이 최신(아키텍처 설계서는 D83까지 반영해 12-08 다시 만듦, 사용자 매뉴얼 캡처는 11-15라 휴가 승인함 신청자 열 전 — 본문은 맞아 그대로).
3. **원격 브랜치 정리**(사용자 — 세션은 원격 브랜치를 지울 수 없다): `dev`에 병합된 `claude/*` 11개와 이 세션 브랜치. `claude/vibrant-goodall-waxslk`의 10주차 덱 소스는 `4-7a`로 옮겨 이제 지워도 된다(log/260), `codex/push-code-review`는 넣지 않기로 한 워크플로(log/233) — 삭제 대상. 사용자가 로컬 세션에서 지운다.
4. **`dev` → `main` 병합**(완성본, D39) — 제출 직전, 위 두 가지 뒤.
5. **사용자 확인 필요(남은 작은 것)**: 12주차 덱 12장 각주 "log/233" → "log/236"(세션 수정 거부됨), 교육 자료 운영 게시판 교체 여부(log/229).

**선택(착수 여부는 사용자)**: 작업 단계 측정에서 스크롤 1이 생긴 작업 4개(B05·H01·H02·M01, log/241), 처리 대기함과 업무지원 기본 필터 수 차이, 종료 지점 회원 앱 안내 띠(log/258 B안), DB 부분 unique 인덱스를 이용 완료까지 넓히기(ADR-RSV-10 숙제).

## 사용자 승인 대기 (승인 전 착수 금지)

- 지금은 없다.

## 열린 위험 (실운영을 하지 않아 대응은 보류 — 실운영을 다시 검토하면 여기서 시작)

- **순간 몰림 거절**: D50(10-12)의 로그인 몰림 38건·50 rps 조회 47건 거절이 2026-11-22 재측정(log/239)에서는 두 번 모두 0건 — 원인은 그때도 지금도 미확인이라 "해결"이 아니라 "재현 안 됨"이다. 서버 처리 시간 W(D50 약 40ms)는 이번에 CloudWatch로 다시 재지 않았다. 세션 모드에선 쉬는 실행 환경도 풀러 자리를 쥔다 — 배포 때 옛 버전 삭제로 막는다(D83). 같은 오류가 나면 D83의 수동 복구.
- **무료 한도**: 방문당 호출이 가정(10회)을 넘으면(실측 3~11회) Workers 하루 10만 건에 닿는다 — 일일 요청 9만이면 유료 검토(D40). DB 500MB는 예약·결제 이력만으로 1~1.5년(design-constants ⑮, 가정).
- **Worker 로그인 rate limit은 연결을 재사용할 때만 걸린다**(log/079) — 2차 방어는 Lambda 상한 10 + 503.
- **비밀값 노출 수용**: `ORIGIN_SECRET`·DB 비밀번호가 대화에 노출된 채(security-plan S1, log/168). 이상 접속·비용 경보가 오면 즉시 교체: `.env` → `set-lambda-env.sh` → Actions 재배포, Worker는 `wrangler secret put ORIGIN_SECRET`.
- **새 테이블 RLS는 손으로**: 배포 DB의 RLS(정책 없이 켜서 PostgREST 차단)는 저장소 밖에만 있다. 테이블을 만드는 Prisma 마이그레이션을 배포하면 Supabase에서 `ENABLE ROW LEVEL SECURITY`를 따로 해야 한다 — 빠뜨린 3개를 log/189에서 켬.
- **AWS 지출 한도 없음**: 예산 경보($1/$5/$20)·Lambda 경보(오류·지연·메모리 85%, SNS 이메일)는 있고 대응은 수동. 경보 메일의 unsubscribe 링크를 누르면 구독이 지워진다.
- **열람 기록 누적**: 자동 삭제가 없어 2027-10-10부터 연 1회 [data-retention](architecture/data-retention.md) 절차로 수동 삭제(배포 DB 쓰기, 승인).
- **회원 웹 refresh token이 localStorage**(D41) — 공지 서식 HTML(D62)은 허용 목록 정화 두 겹. 허용 목록을 넓히면 쿠키 전환을 함께 검토. 빌드 순서(admin → member)를 어기면 `dist/m`이 지워진 채 배포된다(`npm run build:web` 사용).
- **화면 검증 범위**: 화면 자동 테스트는 역할별 핵심 경로 36건 — 그 밖의 동작(직원 수정·퇴사 화면, 회원 웹 날짜 띠, 계약 파일 이관·정리 버튼)은 lint·빌드와 수동 점검까지.
- **로컬 Windows 개발 환경**: Docker Desktop이 지난 실행의 소켓 파일(`%LOCALAPPDATA%\Docker\run`)을 못 치워 엔진이 안 뜨는 일이 반복된다 — 사용자가 Docker Desktop을 다시 띄우면 풀렸다. `e2e/reset-db.mjs`·`serve.mjs`는 Windows 경로 버그로 `npm run e2e`가 로컬 Windows에서 실패한다(CI 무관, log/191 — 전용 DB 초기화를 손으로 하고 임시 설정으로 우회). `.env`에 `DIRECT_URL`이 없어 Prisma 명령은 두 URL을 직접 넘긴다.
