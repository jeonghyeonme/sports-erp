import { expect, test } from '@playwright/test';
import { ACCOUNTS, adminLogin, apiAs, kstDate } from './helpers';

// D61 — 처리 대기함·배지. 직원이 휴가를 신청하면 지점 관리자 대시보드 첫 카드에 "승인 대기 휴가"가 뜨고, 누르면 근태관리로 간다.
// 메뉴 옆 배지는 승인하면 바로 준다.
test('지점 관리자: 대시보드 처리 대기에서 승인 대기 휴가로 바로 간다', async ({ page }) => {
  const staff = await apiAs(ACCOUNTS.seochoStaff);
  // 날짜를 고정해 두면 admin-attendance(오늘 + 7·8일)와 겹치는 주에 휴가 중복 409가 난다(log/254) — 3주 뒤로 둔다.
  const day = kstDate(21);
  const res = await staff.post('leave-requests', { data: { type: 'ANNUAL', startDate: day, endDate: day } });
  expect(res.status()).toBe(201);
  await staff.dispose();

  await adminLogin(page, ACCOUNTS.seochoAdmin);
  const inbox = page.locator('.inbox-card');
  await expect(inbox).toContainText('처리 대기');
  const leave = inbox.getByRole('link', { name: /승인 대기 휴가/ });
  await expect(leave).toBeVisible();
  await leave.click();
  await expect(page).toHaveURL(/\/attendance$/);

  // 배지 — 근태관리 메뉴 옆 숫자와 상단 "처리 대기" 합계. 승인하면(쓰기 성공 → 대기함 다시 받음) 메뉴 배지가 1 준다.
  const navBadge = page.locator('nav a[href="/attendance"] .nav-badge');
  await expect(navBadge).toBeVisible();
  await expect(page.locator('.inbox-pill')).toBeVisible();
  const before = Number(await navBadge.innerText());
  const approvals = page.locator('div', { has: page.locator('h3', { hasText: '휴가 승인함' }) }).last();
  // log/257 — 승인함 행에 신청자 이름이 보이고, 누르면 그 직원 상세로 갈 수 있다.
  await expect(approvals.locator('tr', { hasText: day }).getByRole('link', { name: '박서연' })).toBeVisible();
  await approvals.locator('tr', { hasText: day }).getByRole('button', { name: '승인' }).click();
  if (before > 1) await expect(navBadge).toHaveText(String(before - 1));
  else await expect(navBadge).toHaveCount(0);
});
