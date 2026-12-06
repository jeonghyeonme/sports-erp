// 최종 제출 폴더 조립(D67과 같은 방식 — 한 폴더에 모으고 압축은 사용자가 한다).
//   node scripts/deliverables/pack-final.mjs [출력 폴더]   → 기본 ./최종제출 (저장소에는 올리지 않는다 — .gitignore)
// 2026-12-06(log/260): 제출 조건이 아직 안 나와 **산출물만** 담는다 — 산출물 8종(RFP 산출물 표 p.7 + 과업4 매뉴얼)과
// RFP 이행 증빙. 최종 보고서·발표자료·소스 등은 조건이 나오면 폴더를 더한다.
// 저장소의 docs/deliverables에서 복사만 한다. 산출물을 고쳤다면 먼저 각 생성기(scripts/deliverables/*)로 다시 만든다.
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { GROUPS } from './submission-groups.mjs';

const ROOT = fileURLToPath(new URL('../..', import.meta.url)); // .pathname은 Windows에서 /C:/…가 되어 경로가 깨진다
const SRC = join(ROOT, 'docs/deliverables');
const OUT = process.argv[2] ?? join(ROOT, '최종제출');

const DIRS = { outputs: '01_산출물', evidence: '02_RFP이행증빙' };
const OUTPUTS = GROUPS.flatMap((g) => g[4]);
const EVIDENCE = 'RFP이행증빙.pdf';
const EXTRA = [['교육자료_빠른시작.docx', '산출물5_사용교육자료']]; // PDF의 편집용 원본도 같이 둔다

for (const f of [EVIDENCE, ...OUTPUTS.map(([n]) => n), ...EXTRA.map(([n]) => n)])
  if (!existsSync(join(SRC, f))) throw new Error(`docs/deliverables에 없음: ${f} — 생성기를 먼저 돌린다`);
const known = new Set([EVIDENCE, ...OUTPUTS.map(([n]) => n), ...EXTRA.map(([n]) => n)]);
const unknown = readdirSync(SRC, { withFileTypes: true }).filter((e) => e.isFile() && !known.has(e.name)).map((e) => e.name);
if (unknown.length) throw new Error(`목록에 없는 산출물: ${unknown.join(', ')} — submission-groups.mjs에 넣을지 정한다`);

rmSync(OUT, { recursive: true, force: true });
for (const d of Object.values(DIRS)) mkdirSync(join(OUT, d), { recursive: true });
copyFileSync(join(SRC, EVIDENCE), join(OUT, DIRS.evidence, EVIDENCE));
for (const [dir, , , , files] of GROUPS) {
  mkdirSync(join(OUT, DIRS.outputs, dir), { recursive: true });
  for (const [n] of files) copyFileSync(join(SRC, n), join(OUT, DIRS.outputs, dir, n));
}
for (const [n, dir] of EXTRA) copyFileSync(join(SRC, n), join(OUT, DIRS.outputs, dir, n));

const DEMO = 'https://sports-erp-api-gateway.01-beauty-minimal.workers.dev';
const today = new Date(Date.now() + 9 * 3600_000).toISOString().slice(0, 10);
writeFileSync(join(OUT, 'README.txt'), `스포이즘 ERP — 최종 제출 묶음
기준일 ${today}

아파트·오피스텔 커뮤니티 시설 위탁운영사를 위한 다지점 관리 시스템. 제안요청서(RFP)를 받아
분석·설계·구현·검증까지 진행했다. 이 묶음에는 RFP가 요구한 산출물과 이행 증빙이 들어 있다.

────────────────────────────────────────
${DIRS.outputs} — 제안요청서 산출물 표(p.7)의 항목마다 한 폴더(+ 과업4 매뉴얼).
  [ ] 안은 RFP 이행 증빙의 조항 번호와 이행 상태다. 자세한 설명은 ${DIRS.outputs}/읽어보기.txt.
${GROUPS.map(([dir, rfp, st, , files]) => `  ${dir}/   [${st}]\n      ${rfp}\n${files.map(([n]) => `      - ${n}`).join('\n')}`).join('\n')}

${DIRS.evidence}
  ${EVIDENCE} — 제안요청서 72조항마다 원문, 이행 상태, 구현한 것, 결정 기록, 실제 화면.
  충족률 100%는 해당 없음 10조항·의도적 제외 3조항을 분모에서 뺀 59/59다(전체 72조항 기준 82%).

────────────────────────────────────────
직접 써 보기(시연용 — 실제 운영 서비스가 아니다)
  관리자 웹  ${DEMO}
  회원 앱    ${DEMO}/m/   (휴대폰으로 열면 홈 화면에 설치할 수 있다)
  로그인 화면의 데모 계정 버튼을 누르면 비밀번호 입력 없이 들어간다.
  시연 데이터는 공용이라 다른 사람이 바꿔 놓았을 수 있다.
`);
writeFileSync(join(OUT, DIRS.outputs, '읽어보기.txt'), `제안요청서 산출물 표(p.7)의 항목마다 한 폴더로 묶었다. 폴더 이름의 번호가 RFP의 산출물 번호다.
상태: 완료 = RFP가 말한 것을 그대로 했다 · 조정 = 결과는 냈고 방식을 바꿨다 · 제외 = 의도적으로 하지 않았다.

${GROUPS.map(([dir, rfp, st, note, files]) => `${dir}\n  RFP   ${rfp}\n  상태  ${st}\n  ${note}\n${files.map(([n, d]) => `  - ${n} — ${d}`).join('\n')}`).join('\n\n')}

산출물5에는 교육 자료 PDF와 함께 편집용 원본(교육자료_빠른시작.docx)도 넣었다.
`);
console.log(`작성: ${OUT}`);
console.log(`  ${DIRS.outputs}/ ${GROUPS.length}개 폴더 ${OUTPUTS.length + EXTRA.length}개 파일, ${DIRS.evidence}/${EVIDENCE}, README.txt`);
