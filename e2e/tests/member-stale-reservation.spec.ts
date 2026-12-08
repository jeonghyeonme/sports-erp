import { expect, test } from '@playwright/test';
import { ACCOUNTS, apiAs, kstDate, memberLogin } from './helpers';

// log/254 — 회원이 내 예약을 열어 둔 사이 지점이 체크인하면, 회원 화면에 "예약 취소" 버튼이 옛 상태로 남았다.
// 다른 창에서 돌아오면 목록을 뒤에서 다시 받아 이용 완료로 옮긴다. 예약·결제·체크인은 api로 만든다(화면은 member-reserve·admin-branch가 본다).
test('회원: 내 예약을 열어 둔 사이 체크인되면 돌아왔을 때 취소 버튼이 사라진다', async ({ page }) => {
  const admin = await apiAs(ACCOUNTS.seochoAdmin);
  const member = await apiAs(ACCOUNTS.seochoMember);
  // 체크인은 회차 당일만(ADR-RSV-08) — 오늘 늦은 회차를 연다
  const slot = await admin.post('programs/program-seocho-yoga/slots', { data: { date: kstDate(0), startTime: '23:30', endTime: '23:59' } });
  expect(slot.ok(), await slot.text()).toBeTruthy();
  const reserved = await member.post('reservations', { data: { scheduleSlotId: (await slot.json()).data.id } });
  expect(reserved.ok(), await reserved.text()).toBeTruthy();
  const reservationId = (await reserved.json()).data.id as string;
  const paid = await member.post(`payments/${reservationId}/mock-pay`);
  expect(paid.ok(), await paid.text()).toBeTruthy();

  await memberLogin(page, ACCOUNTS.seochoMember);
  await page.getByRole('navigation', { name: '주요 메뉴' }).getByRole('link', { name: '내 예약' }).click(); // 하단 탭
  const upcoming = page.locator('section', { has: page.locator('h2', { hasText: '다가오는 예약' }) });
  const card = upcoming.locator('li', { hasText: '23:30' });
  await expect(card.getByRole('button', { name: '예약 취소' })).toBeVisible();

  // 지점 관리자가 다른 창에서 체크인한다
  const checkedIn = await admin.patch(`reservations/${reservationId}/check-in`);
  expect(checkedIn.ok(), await checkedIn.text()).toBeTruthy();
  await admin.dispose();
  await member.dispose();

  // 회원이 이 창으로 돌아온다
  await page.evaluate(() => window.dispatchEvent(new Event('focus')));
  await expect(upcoming.locator('li', { hasText: '23:30' })).toHaveCount(0);
  const past = page.locator('section', { has: page.locator('h2', { hasText: '지난·취소한 예약' }) });
  await expect(past.locator('li', { hasText: '23:30' })).toBeVisible();
});
