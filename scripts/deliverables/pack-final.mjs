// 최종 제출 폴더 조립 — 중간 제출(pack-midterm.mjs, D67)과 같은 모양: 한 폴더에 모으고 압축은 사용자가 한다.
//   node scripts/deliverables/pack-final.mjs [출력 폴더]   → 기본 ./최종제출 (저장소에는 올리지 않는다 — .gitignore)
// 2026-12-08: 중간 제출 때 실제로 낸 모양(주차별 N주차_발표자료.pdf, 산출물 04_01~04_05)을 따른다(log/260).
//   node scripts/deliverables/pack-final.mjs [출력 폴더] --midterm <중간제출 폴더>
//     → 중간 제출 때 낸 1~6주차 발표자료 PDF와 중간보고서 PDF를 그 폴더(압축을 푼 것)에서 가져온다(없으면 안내 파일에 주소만).
//   node scripts/deliverables/pack-final.mjs <이미 만든 폴더> --outputs-only
//     → 02·04와 README.txt만 다시 만든다. 사용자가 PDF를 채운 01(최종 보고서)·03(주차별 발표자료)은 건드리지 않는다.
// 저장소에 있는 것(산출물, RFP 이행 증빙, 부하 측정 원본, 시연 문서, 1주차 PPT)은 복사한다. 아티팩트로만 있는 발표 덱은
// 사용자가 PDF로 내보내 넣는다 — 폴더마다 무엇을 넣을지 안내 파일에 적는다(log/260).
// 산출물을 고쳤다면 먼저 각 생성기(scripts/deliverables/*)로 다시 만든 뒤 이 스크립트를 돌린다.
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { GROUPS } from './submission-groups.mjs';

const ROOT = fileURLToPath(new URL('../..', import.meta.url)); // .pathname은 Windows에서 /C:/…가 되어 경로가 깨진다
const SRC = join(ROOT, 'docs/deliverables');
const PRES = join(ROOT, 'docs/presentation');
const args = process.argv.slice(2);
const OUTPUTS_ONLY = args.includes('--outputs-only');
const mi = args.indexOf('--midterm');
const MIDTERM = mi >= 0 ? args[mi + 1] : null;
const OUT = args.find((a, i) => !a.startsWith('--') && i !== mi + 1) ?? join(ROOT, '최종제출');
if (mi >= 0 && !MIDTERM) throw new Error('--midterm 뒤에 중간 제출 폴더(압축을 푼 것)를 준다');

const DIRS = {
  report: '01_최종보고서',
  evidence: '02_증빙자료',
  weekly: '03_주차별발표자료',
  outputs: '04_산출물',
};
// 산출물 폴더 — 중간 제출 때 실제로 낸 이름(04_01_ERP 앱 …)을 따른다. 과업4 매뉴얼은 04_05에 함께(중간 제출과 같다).
const FOLDER = ['04_01_ERP 앱', '04_02_경영관리현황분석', '04_03_개발작업계획서', '04_04_단계별개발진행보고서', '04_05_사용교육자료', '04_05_사용교육자료'];
if (FOLDER.length !== GROUPS.length) throw new Error('submission-groups.mjs의 GROUPS가 바뀌었다 — FOLDER를 맞춘다');
const FINAL_GROUPS = GROUPS.map((g, i) => [FOLDER[i], ...g.slice(1)]);
const OUTPUTS = GROUPS.flatMap((g) => g[4]);
const EVIDENCE = 'RFP이행증빙.pdf';
const EXTRA_OUTPUTS = []; // 중간 제출처럼 교육 자료는 PDF만
const REPO = 'https://github.com/jeonghyeonme/sports-erp';
const DEMO = 'https://sports-erp-api-gateway.01-beauty-minimal.workers.dev';

// 증빙 — [저장소 경로, 묶음 안 경로, 한 줄 설명]
const LOAD_DIR = 'assets/4-10_13주차발표/deck-source/data';
const EVIDENCE_FILES = [
  [join(SRC, EVIDENCE), EVIDENCE, '제안요청서 72조항마다 원문·이행 상태·구현한 것·결정 기록·실제 화면'],
  [join(PRES, LOAD_DIR, 'k6-2026-11-22-current.txt'), '운영부하측정_2026-11-22/k6-current.txt', '운영 서버 부하·스트레스·회복 측정 k6 출력 원본(조회 8종)'],
  [join(PRES, LOAD_DIR, 'k6-2026-11-22-legacy.txt'), '운영부하측정_2026-11-22/k6-legacy.txt', '같은 측정, 10월 측정과 같은 조회 4종(비교용)'],
  [join(PRES, LOAD_DIR, 'loadtest.json'), '운영부하측정_2026-11-22/loadtest.json', '측정 구간·결과·통과 기준 정리(발표 숫자의 원천)'],
];
// 14주차(최종) 발표 시연에서 올린 문서(저장소에 있음) — 증빙자료에 둔다
const DEMO_FILES = ['송파점_위탁운영계약서_2회차_시연용.pdf', '송파점_해지합의서_시연용.pdf'].map((n) => [
  join(PRES, 'assets/4-11_최종발표/demo-files', n), `14주차_시연에_쓴_문서/${n}`]);
// 주차별 발표 — [주차, 날짜, 출처]. 7~9주차는 중간고사 기간이라 주차 발표가 없고 중간보고서로 냈다(사용자, 2026-12-08).
// 출처: midterm = 중간 제출 폴더의 03_주차별발표자료 안 파일 이름(--midterm으로 가져온다), url = 아티팩트(사용자가 PDF로 내보냄)
const WEEKLY = [
  [1, '9/7', { midterm: '1주차_발표자료.pdf', url: '저장소 docs/presentation/assets/4-1_1주차발표/1주차발표_2026-09-07.pptx' }],
  [2, '9/14', { midterm: '2주차_발표자료.pdf', url: 'https://claude.ai/code/artifact/cea04fa5-eabc-4b78-a55b-838a5da1a402' }],
  [3, '9/21', { midterm: '3주차_발표자료.pdf', url: 'https://claude.ai/artifact/GBiFad42sswiYAs82BUqLU' }],
  [4, '9/28', { midterm: '4주차_발표자료.pdf', url: 'https://claude.ai/artifact/HGeWH6auvL1k9TjjCo31Hk' }],
  [5, '10/5 종합', { midterm: '5주차_발표자료.pdf', url: 'https://claude.ai/artifact/M6jdRHTH54pfGy884PiyxG' }],
  [6, '10/11', { midterm: '6주차_발표자료.pdf', url: 'https://claude.ai/artifact/Tk7TD8yx1bWthxvGsVHxpQ' }],
  [10, '11/2', { url: 'https://claude.ai/artifact/YS4CX2S87R882cwTdjPxzZ' }],
  [11, '11/9', { url: 'https://claude.ai/artifact/XVecKCuRR2Js23EYSAgDVk' }],
  [12, '11/16', { url: 'https://claude.ai/artifact/XE6YHQsgbGyPxvbKt4vbM2' }],
  [13, '11/23', { url: 'https://claude.ai/artifact/SsVt82tXqZVNUrigqD5WuG' }],
  [14, '최종 발표', { url: 'https://claude.ai/artifact/DHahy8x9CNFNsGn5m8qMhB' }],
];
const MIDTERM_REPORT = { midterm: join('01_중간보고서', '중간보고서.pdf'), url: 'https://claude.ai/artifact/M2NBGeZcaBdTgkT1msjwQb' };
const weeklyName = (w) => `${w}주차_발표자료.pdf`;
// 최종 보고서 덱(구성안 docs/presentation/4-12_최종보고서_슬라이드구성.md) — 만든 뒤 주소를 넣는다
const REPORT_DECK = 'https://claude.ai/artifact/QVicH2JbhRqNLSaysy3p46';

// 빠진 파일·목록에 없는 산출물이 있으면 멈춘다(빠뜨리거나 잘못 넣지 않게)
const need = [
  ...[EVIDENCE, ...OUTPUTS.map(([n]) => n), ...EXTRA_OUTPUTS.map(([n]) => n)].map((n) => join(SRC, n)),
  ...EVIDENCE_FILES.map(([p]) => p), ...DEMO_FILES.map(([p]) => p),
  ...(MIDTERM ? [...WEEKLY.filter(([, , s]) => s.midterm).map(([, , s]) => join(MIDTERM, '03_주차별발표자료', s.midterm)), join(MIDTERM, MIDTERM_REPORT.midterm)] : []),
];
for (const p of need) if (!existsSync(p)) throw new Error(`없음: ${p} — 생성기를 먼저 돌리거나 경로를 고친다`);
const known = new Set([EVIDENCE, ...OUTPUTS.map(([n]) => n), '교육자료_빠른시작.docx']); // docx는 교육 자료 PDF의 편집용 원본 — 묶음에는 PDF만
const unknown = readdirSync(SRC, { withFileTypes: true }).filter((e) => e.isFile() && !known.has(e.name)).map((e) => e.name);
if (unknown.length) throw new Error(`목록에 없는 산출물: ${unknown.join(', ')} — submission-groups.mjs에 넣을지 정한다`);

const put = (from, dir, rel) => {
  const to = join(OUT, dir, rel);
  mkdirSync(join(to, '..'), { recursive: true });
  copyFileSync(from, to);
};

if (OUTPUTS_ONLY) {
  const missingDirs = Object.values(DIRS).filter((d) => !existsSync(join(OUT, d)));
  if (missingDirs.length) throw new Error(`${OUT}에 ${missingDirs.join(', ')} 폴더가 없다 — 01~04 폴더가 바로 들어 있는 폴더를 준다`);
  for (const d of [DIRS.evidence, DIRS.outputs]) rmSync(join(OUT, d), { recursive: true, force: true });
} else {
  rmSync(OUT, { recursive: true, force: true });
}
for (const d of Object.values(DIRS)) mkdirSync(join(OUT, d), { recursive: true });

// 02 증빙자료
for (const [from, rel] of EVIDENCE_FILES) put(from, DIRS.evidence, rel);
for (const [from, rel] of DEMO_FILES) put(from, DIRS.evidence, rel);
writeFileSync(join(OUT, DIRS.evidence, '읽어보기.txt'), `이 폴더는 "한 것"을 확인할 수 있는 근거다.

${EVIDENCE_FILES.map(([, rel, d]) => `- ${rel}\n    ${d}`).join('\n')}

저장소에서 직접 확인할 수 있는 것(파일로 옮기지 않았다)
- 소스·문서 전체: ${REPO} (완성본은 main 브랜치)
- 자동 테스트: ${REPO}/actions — 모든 변경마다 api 테스트(실제 DB, 680건 남짓)·화면 자동 테스트(36건)·lint·빌드·문서 검사가 돈다.
- 결정 기록(왜 그렇게 만들었나): 저장소 docs/decisions/ · 도메인별 설계와 검증 현황: docs/domains/
- 진행 기록(무슨 일이 있었나): docs/log/

부하 측정 숫자의 해석(실제 처리량 역산 등)은 14주차(최종) 발표 덱 "넘치면 빨리 거절하고 곧 돌아온다" 장과 노트에 있다.
`);
// 04 산출물
for (const [dir, , , , files] of FINAL_GROUPS) for (const [n] of files) put(join(SRC, n), DIRS.outputs, join(dir, n));
for (const [n, dir] of EXTRA_OUTPUTS) put(join(SRC, n), DIRS.outputs, join(dir, n));
writeFileSync(join(OUT, DIRS.outputs, '읽어보기.txt'), `제안요청서 산출물 표(p.7)의 항목마다 한 폴더로 묶었다. 폴더 이름의 번호가 RFP의 산출물 번호다.
상태: 완료 = RFP가 말한 것을 그대로 했다 · 조정 = 결과는 냈고 방식을 바꿨다 · 제외 = 의도적으로 하지 않았다.

${FINAL_GROUPS.map(([dir, rfp, st, note, files]) => `${dir}\n  RFP   ${rfp}\n  상태  ${st}\n  ${note}\n${files.map(([n, d]) => `  - ${n} — ${d}`).join('\n')}`).join('\n\n')}

04_05에는 교육 자료와 과업4의 사용자 매뉴얼을 함께 넣었다(중간 제출과 같다).
`);

const today = new Date(Date.now() + 9 * 3600_000).toISOString().slice(0, 10);
writeFileSync(join(OUT, 'README.txt'), `스포이즘 ERP — 최종 제출 묶음
기준일 ${today}

아파트·오피스텔 커뮤니티 시설 위탁운영사를 위한 다지점 관리 시스템. 제안요청서(RFP)를 받아
분석·설계·구현·검증까지 진행했다. 처음 보신다면 01의 최종 보고서 하나로 전체 맥락(사업 구조, 설계,
RFP 이행 현황, 검증, 진행 경과)을 볼 수 있고, 나머지는 그 근거다.

────────────────────────────────────────
${DIRS.report}
  최종보고서.pdf — 혼자 넘겨 읽는 슬라이드 보고서. 들어가며 · 맥락 · 설계 · RFP 이행 현황 ·
  확인 · 진행 경과 · 마무리. 맥락만 보시려면 Ⅱ장까지 읽으면 된다.

${DIRS.evidence}
  ${EVIDENCE} — 제안요청서 72조항마다 원문, 이행 상태, 구현한 것, 결정 기록, 실제 화면.
    충족률 100%는 해당 없음 10조항·의도적 제외 3조항을 분모에서 뺀 59/59다(전체 72조항 기준 82%).
  운영부하측정_2026-11-22/ — 운영 서버에 직접 건 부하·스트레스·회복 측정의 원본 출력.
  14주차_시연에_쓴_문서/ — 최종 발표 시연에서 올린 계약서·해지 합의서(시연용 견본, 실제 계약 아님).
  읽어보기.txt — 저장소에서 확인할 수 있는 근거(소스, 자동 테스트, 결정·진행 기록)의 위치.

${DIRS.weekly}
  1주차(9/7)부터 14주차(최종 발표)까지 발표에 실제로 쓴 자료 ${WEEKLY.length}개.
  7~9주차는 중간고사 기간이라 주차 발표 대신 중간보고서를 냈다 — 중간보고서.pdf로 함께 넣었다.

${DIRS.outputs} — 제안요청서 산출물 표(p.7)의 항목마다 한 폴더(+ 과업4 매뉴얼).
  [ ] 안은 RFP 이행 증빙의 조항 번호와 이행 상태다.
${FINAL_GROUPS.map(([dir, rfp, st, , files]) => `  ${dir}/   [${st}]\n      ${rfp}\n${files.map(([n]) => `      - ${n}`).join('\n')}`).join('\n')}

────────────────────────────────────────
직접 써 보기(시연용 — 실제 운영 서비스가 아니다)
  관리자 웹  ${DEMO}
  회원 앱    ${DEMO}/m/   (휴대폰으로 열면 홈 화면에 설치할 수 있다)
  로그인 화면의 데모 계정 버튼을 누르면 비밀번호 입력 없이 들어간다.
    본사        직원 관리(채용·파견) → 지점 목록 → 송파점 갱신 리포트·계약 회차
    지점 관리자  예약 관리(체크인)·주간 시간표 → 근태관리 휴가 승인함 → 상단 회원 찾기
    회원        예약하기 → 결제(모의) → 홈 혼잡도·내 PT
  시연 데이터는 공용이라 다른 사람이 바꿔 놓았을 수 있다.
소스: ${REPO}
`);

if (OUTPUTS_ONLY) {
  console.log(`다시 만듦: ${DIRS.evidence}/, ${DIRS.outputs}/, README.txt — ${DIRS.report}·${DIRS.weekly}은 그대로`);
  process.exit(0);
}
// 01 최종 보고서 — 덱 PDF는 사용자가 내보내 넣는다
writeFileSync(join(OUT, DIRS.report, '여기에_넣을_것.txt'), `최종 보고서 덱을 PDF로 내보내 "최종보고서.pdf"로 넣는다.
덱: ${REPORT_DECK} (Share › Export › PDF)
다 넣었으면 이 파일은 지운다.
`);
// 03 주차별 — --midterm이면 중간 제출 때 낸 PDF를 가져오고, 나머지는 아티팩트를 사용자가 PDF로 내보낸다
const todo = [];
for (const [w, date, s] of WEEKLY) {
  if (MIDTERM && s.midterm) put(join(MIDTERM, '03_주차별발표자료', s.midterm), DIRS.weekly, weeklyName(w));
  else todo.push(`  ${weeklyName(w)}  ← ${w}주차(${date})  ${s.url}${s.midterm ? '  (중간 제출 폴더에 이미 있음)' : ''}`);
}
if (MIDTERM) put(join(MIDTERM, MIDTERM_REPORT.midterm), DIRS.weekly, '중간보고서.pdf');
else todo.push(`  중간보고서.pdf  ← 7~9주차(중간고사)  ${MIDTERM_REPORT.url}  (중간 제출 폴더 01_중간보고서에 이미 있음)`);
writeFileSync(join(OUT, DIRS.weekly, '여기에_넣을_것.txt'), todo.length
  ? `발표에 쓴 덱을 PDF로 내보내 아래 파일 이름으로 넣는다(Share › Export › PDF).\n${todo.join('\n')}\n다 넣었으면 이 파일은 지운다.\n`
  : '모두 넣었다 — 이 파일은 지운다.\n');
console.log(`작성: ${OUT}`);
console.log(`  ${DIRS.evidence}/ ${EVIDENCE_FILES.length + DEMO_FILES.length}개, ${DIRS.weekly}/ ${MIDTERM ? '중간 제출 PDF 7개' : '없음'}, ${DIRS.outputs}/ ${new Set(FOLDER).size}개 폴더 ${OUTPUTS.length + EXTRA_OUTPUTS.length}개 파일, README.txt`);
console.log(`  사용자가 채울 곳: ${DIRS.report}/ (최종보고서.pdf), ${DIRS.weekly}/ (${todo.length}개 PDF)`);
