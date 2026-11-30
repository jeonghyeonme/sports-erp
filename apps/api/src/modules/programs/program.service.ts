import { Injectable } from '@nestjs/common';
import { Prisma, Program, ScheduleSlot } from '@prisma/client';
import { ProgramResponse, ScheduleSlotResponse } from '../../common/api-response.types';
import { AppException } from '../../common/exceptions/app.exception';
import { kstHoursMinutes, todayKst, toKstDateString } from '../../common/date/kst-date';
import { PrismaService } from '../../prisma/prisma.service';
import { ACTIVE_RESERVATION_STATUSES, SEAT_RESERVATION_STATUSES } from '../../prisma/integrity';

// RFP 강사·프로그램 게시 "종목별 강사 정보 게시" — 회원 웹이 강사 목록을 따로 부르지 않게 소개·전문 종목을 함께 싣는다
// (방문당 호출 수 design-constants ⑩, log/114). 연락처는 싣지 않는다.
export type ProgramView = ProgramResponse & {
  branchName?: string;
  instructorName?: string;
  instructorSpecialty?: string;
  instructorBio?: string;
  // 목록(list)에서만 — 지금 이후에 시작하는 회차 수. 회원 웹이 회차가 없는 프로그램 카드를 비활성으로 보인다(log/242).
  upcomingSlotCount?: number;
};

type ProgramInput = {
  name: string;
  category: string;
  ageGroup: ProgramResponse['ageGroup'];
  description?: string;
  pricingType: ProgramResponse['pricingType'];
  price: number;
  capacity?: number;
  ptPackageSessions?: number;
  facilityId?: string;
  instructorId?: string;
  startDate: string;
  endDate?: string;
};

// 강사프로그램게시 A-3 상태 전이표. ENDED는 종결 상태라 다음 상태가 없다.
const PROGRAM_STATUS_TRANSITIONS: Record<ProgramResponse['status'], ProgramResponse['status'][]> = {
  PREPARING: ['RUNNING', 'ENDED'],
  RUNNING: ['PAUSED', 'ENDED'],
  PAUSED: ['RUNNING', 'ENDED'],
  ENDED: [],
};
const PROGRAM_STATUSES = Object.keys(PROGRAM_STATUS_TRANSITIONS);
const PRICING_TYPES: ProgramResponse['pricingType'][] = ['FREE_ACCESS', 'PAID_SESSION', 'PT_PACKAGE'];
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const AGE_GROUPS: Program['ageGroup'][] = ['ALL', 'CHILD', 'TEEN', 'ADULT', 'SENIOR'];
// 강사프로그램게시 ADR-PRG-04 — 시간대는 회차 시작 시각("HH:mm", 0 채움이라 문자열 비교가 시각 비교와 같다)으로 나눈다.
export const TIME_BANDS = {
  MORNING: { gte: '00:00', lt: '12:00' },
  AFTERNOON: { gte: '12:00', lt: '18:00' },
  EVENING: { gte: '18:00', lt: '24:00' },
} as const;
export type TimeBand = keyof typeof TIME_BANDS;

const dateOf = (d: string) => new Date(`${d}T00:00:00Z`);
const withNames = {
  branch: { select: { name: true } },
  instructor: { select: { name: true, specialty: true, bio: true } },
} as const;

const ACTIVE = [...ACTIVE_RESERVATION_STATUSES] as Array<'REQUESTED' | 'CONFIRMED'>;
const SEAT = [...SEAT_RESERVATION_STATUSES] as Array<'REQUESTED' | 'CONFIRMED' | 'COMPLETED'>; // ADR-RSV-10

/**
 * 프로그램·회차 — D31. 원천은 DB다.
 * D31에서 둔 mock 미러는 D32(예약·회원 이관)로 마지막 독자가 사라져 없앴다 — 예약 집계도 DB에서 센다.
 */
@Injectable()
export class ProgramService {
  constructor(private readonly prisma: PrismaService) {}

  // ── 조회 ──────────────────────────────────────────────

  async list(filter: {
    branchId?: string;
    status?: string;
    pricingType?: string;
    category?: string;
    ageGroup?: string;
    timeBand?: string;
  }): Promise<ProgramView[]> {
    // 예전 mock은 모르는 값으로 거르면 빈 목록이었다 — enum 밖 값을 DB로 보내 500이 나지 않게 같은 동작을 유지한다.
    if (filter.status && !PROGRAM_STATUSES.includes(filter.status)) return [];
    if (filter.pricingType && !PRICING_TYPES.includes(filter.pricingType as ProgramResponse['pricingType'])) return [];
    if (filter.ageGroup && !AGE_GROUPS.includes(filter.ageGroup as Program['ageGroup'])) return [];
    if (filter.timeBand && !(filter.timeBand in TIME_BANDS)) return [];
    // ADR-PRG-04 — 시간대: 오늘(KST) 이후 회차 중 그 시간대에 시작하는 회차가 하나라도 있는 프로그램.
    // 회차가 없는 상시 이용(FREE_ACCESS) 프로그램은 시간대로 거르면 빠진다(시간이 정해져 있지 않다).
    const band = filter.timeBand ? TIME_BANDS[filter.timeBand as TimeBand] : undefined;
    const rows = await this.prisma.program.findMany({
      where: {
        branchId: filter.branchId,
        status: filter.status as Program['status'] | undefined,
        pricingType: filter.pricingType as Program['pricingType'] | undefined,
        category: filter.category || undefined,
        ageGroup: filter.ageGroup as Program['ageGroup'] | undefined,
        scheduleSlots: band
          ? { some: { date: { gte: dateOf(todayKst()) }, startTime: { gte: band.gte, lt: band.lt } } }
          : undefined,
      },
      include: { ...withNames, _count: { select: { scheduleSlots: { where: upcomingSlotWhere() } } } },
      orderBy: { id: 'asc' },
    });
    return rows.map((r) => ({ ...toView(r), upcomingSlotCount: r._count.scheduleSlots }));
  }

  async findById(id: string): Promise<ProgramResponse | null> {
    const row = await this.prisma.program.findUnique({ where: { id } });
    return row ? toProgramResponse(row) : null;
  }

  /** 예약및결제 A-5 GET /programs/:id/slots?date= — bookedCount는 캐시 없이 자리를 차지한 예약(요청·확정·이용 완료, ADR-RSV-10)을 센다(예약및결제 A-3). */
  async listSlots(programId: string, date?: string): Promise<Array<ScheduleSlotResponse & { bookedCount: number }>> {
    if (date !== undefined && !DATE_RE.test(date)) return [];
    const rows = await this.prisma.scheduleSlot.findMany({
      where: { programId, date: date ? dateOf(date) : undefined },
      include: { _count: { select: { reservations: { where: { status: { in: SEAT } } } } } },
      orderBy: [{ date: 'asc' }, { startTime: 'asc' }, { id: 'asc' }],
    });
    return rows.map((r) => ({ ...toSlotResponse(r), bookedCount: r._count.reservations }));
  }

  /**
   * ADR-PRG-02 — 상태 전이 응답에 포함할 "오늘(KST) 이후 회차의 유효 예약" 목록. 취소·노쇼·완료 건은
   * 관리자가 조치할 대상이 아니므로 제외한다(활성 예약 — bookedCount는 완료도 센다, ADR-RSV-10).
   */
  async futureActiveReservations(programId: string): Promise<{
    count: number;
    items: Array<{ reservationId: string; memberId: string; memberName?: string; scheduleSlotId: string; date: string; startTime: string }>;
  }> {
    const rows = await this.prisma.reservation.findMany({
      where: {
        status: { in: ACTIVE },
        scheduleSlot: { programId, date: { gte: dateOf(todayKst()) } },
      },
      include: { member: { select: { name: true } }, scheduleSlot: true },
      orderBy: [{ createdAt: 'asc' }, { id: 'asc' }],
    });
    const items = rows.map((r) => ({
      reservationId: r.id,
      memberId: r.memberId,
      memberName: r.member.name,
      scheduleSlotId: r.scheduleSlotId,
      date: toKstDateString(r.scheduleSlot.date),
      startTime: r.scheduleSlot.startTime,
    }));
    return { count: items.length, items };
  }

  // ── 쓰기 ──────────────────────────────────────────────

  // 강사프로그램게시 A-5 POST /programs — BRANCH_ADMIN 전용(컨트롤러에서 강제). 새 프로그램은 PREPARING으로 시작한다.
  async create(branchId: string, input: ProgramInput): Promise<ProgramView> {
    if (input.instructorId) await this.assertInstructorInBranch(input.instructorId, branchId);
    if (input.facilityId) await this.assertFacilityInBranch(input.facilityId, branchId);
    assertCapacityForPricingType(input.pricingType, input.capacity);
    const { price, capacity } = normalizePricing(input);
    const row = await this.prisma.program.create({
      data: {
        branchId,
        facilityId: input.facilityId ?? null,
        instructorId: input.instructorId ?? null,
        name: input.name,
        category: input.category,
        ageGroup: input.ageGroup,
        description: input.description,
        pricingType: input.pricingType,
        price,
        capacity: capacity ?? null,
        ptPackageSessions: input.pricingType === 'PT_PACKAGE' ? (input.ptPackageSessions ?? null) : null,
        status: 'PREPARING',
        startDate: dateOf(input.startDate),
        endDate: input.endDate ? dateOf(input.endDate) : null,
      },
    });
    return this.afterWrite(row.id);
  }

  // 강사프로그램게시 A-5 PATCH /programs/:id — 상태는 여기서 바꿀 수 없다(상태 전이 API 전용).
  // 검증을 전부 끝낸 뒤 한 번의 update로 반영한다 — 중간 실패로 반쪽 수정이 남지 않게(예전 mock과 같은 원칙).
  async update(id: string, input: Partial<ProgramInput>): Promise<ProgramView> {
    const program = await this.requireProgram(id);
    if (input.instructorId) await this.assertInstructorInBranch(input.instructorId, program.branchId);
    if (input.facilityId) await this.assertFacilityInBranch(input.facilityId, program.branchId);
    const pricingType = input.pricingType ?? program.pricingType;
    const capacityIn = input.capacity ?? program.capacity ?? undefined;
    // ADR-PRG-01 — PAID_SESSION은 정원이 원인 시점(생성/수정)에 바로 막혀야 회차 생성 때 뒤늦게 실패하지 않는다.
    assertCapacityForPricingType(pricingType, capacityIn);
    const normalized = normalizePricing({ pricingType, price: input.price ?? program.price, capacity: capacityIn });

    const data: Prisma.ProgramUncheckedUpdateInput = {
      name: input.name,
      category: input.category,
      ageGroup: input.ageGroup,
      description: input.description,
      startDate: input.startDate !== undefined ? dateOf(input.startDate) : undefined,
      pricingType,
      price: normalized.price,
      capacity: normalized.capacity ?? null,
      // ADR-RSV-09 — 패키지 횟수는 PT_PACKAGE에만(CHECK Program_pt_package_ck). 다른 형으로 바꾸면 비운다.
      ptPackageSessions:
        pricingType !== 'PT_PACKAGE' ? null : input.ptPackageSessions !== undefined ? input.ptPackageSessions || null : undefined,
    };
    // 빈 문자열은 "연결 해제"(예전 mock의 `|| undefined`와 같다).
    if (input.instructorId !== undefined) data.instructorId = input.instructorId || null;
    if (input.facilityId !== undefined) data.facilityId = input.facilityId || null;
    if (input.endDate !== undefined) data.endDate = input.endDate ? dateOf(input.endDate) : null;
    await this.prisma.program.update({ where: { id }, data });
    return this.afterWrite(id);
  }

  // 강사프로그램게시 A-5 PATCH /programs/:id/status, A-3 §3-2 전이표. 표에 없는 전이(자기 자신 포함)는 409.
  // DELETE /programs/:id "삭제(소프트)"도 ENDED 전이로 이 메서드를 쓴다(architecture/entities.md D9 소프트 삭제 원칙).
  async updateStatus(id: string, status: ProgramResponse['status']): Promise<ProgramView> {
    const program = await this.requireProgram(id);
    if (!PROGRAM_STATUS_TRANSITIONS[program.status].includes(status)) {
      throw new AppException(
        'INVALID_STATUS_TRANSITION',
        `${program.status} 상태에서 ${status}(으)로 전이할 수 없습니다.`,
        409,
      );
    }
    // 동시에 두 전이가 들어와도 전이표를 우회하지 못하게, 읽은 상태가 그대로일 때만 바꾼다.
    const { count } = await this.prisma.program.updateMany({ where: { id, status: program.status }, data: { status } });
    if (count === 0) {
      throw new AppException('INVALID_STATUS_TRANSITION', '다른 요청이 먼저 상태를 바꿨습니다. 다시 시도하세요.', 409);
    }
    return this.afterWrite(id);
  }

  // 강사프로그램게시 A-5 POST /programs/:id/slots — PAID_SESSION과 PT_PACKAGE(1:1 PT 회차, 예약및결제 ADR-RSV-09).
  // 정원을 비우면 프로그램 정원을, PT는 1명을 쓴다.
  async createSlot(
    programId: string,
    input: { date: string; startTime: string; endTime: string; capacity?: number },
  ): Promise<ScheduleSlotResponse & { bookedCount: number }> {
    const program = await this.requireProgram(programId);
    if (program.pricingType === 'FREE_ACCESS') {
      throw new AppException('SLOT_NOT_APPLICABLE', '자유 이용 프로그램에는 회차를 추가할 수 없습니다.', 400);
    }
    const capacity = input.capacity ?? program.capacity ?? (program.pricingType === 'PT_PACKAGE' ? 1 : undefined);
    if (!capacity || capacity < 1) {
      throw new AppException('INVALID_CAPACITY', '정원은 1명 이상이어야 합니다.', 400);
    }
    const row = await this.prisma.scheduleSlot.create({
      data: {
        programId,
        date: dateOf(input.date),
        startTime: input.startTime,
        endTime: input.endTime,
        capacity,
      },
    });
    return { ...toSlotResponse(row), bookedCount: 0 };
  }

  // ── 내부 ──────────────────────────────────────────────

  private async requireProgram(id: string): Promise<Program> {
    const row = await this.prisma.program.findUnique({ where: { id } });
    if (!row) {
      throw new AppException('PROGRAM_NOT_FOUND', '프로그램을 찾을 수 없습니다.', 404);
    }
    return row;
  }

  // ADR-PRG-03 — 강사·시설은 프로그램과 같은 지점이어야 한다. DB 트리거(D28)가 뒤를 받치지만 앱이 먼저 400으로 알린다.
  private async assertInstructorInBranch(instructorId: string, branchId: string): Promise<void> {
    const row = await this.prisma.instructor.findUnique({ where: { id: instructorId }, select: { branchId: true } });
    if (!row || row.branchId !== branchId) {
      throw new AppException('INSTRUCTOR_BRANCH_MISMATCH', '강사는 프로그램과 같은 지점 소속이어야 합니다.', 400);
    }
  }

  private async assertFacilityInBranch(facilityId: string, branchId: string): Promise<void> {
    const row = await this.prisma.facility.findUnique({ where: { id: facilityId }, select: { branchId: true } });
    if (!row || row.branchId !== branchId) {
      throw new AppException('FACILITY_BRANCH_MISMATCH', '시설은 프로그램과 같은 지점 소속이어야 합니다.', 400);
    }
  }

  private async afterWrite(id: string): Promise<ProgramView> {
    return toView(await this.prisma.program.findUniqueOrThrow({ where: { id }, include: withNames }));
  }
}

// ADR-PRG-01 — PAID_SESSION은 정원이 예약 가능 좌석 수 그 자체라 추측해서 기본값을 넣으면 안 된다.
function assertCapacityForPricingType(pricingType: ProgramResponse['pricingType'], capacity?: number): void {
  if (pricingType === 'PAID_SESSION' && (capacity === undefined || capacity < 1)) {
    throw new AppException(
      'PROGRAM_CAPACITY_REQUIRED',
      'PAID_SESSION 프로그램은 정원(capacity)을 1명 이상 지정해야 합니다.',
      400,
    );
  }
}

// 강사프로그램게시 A-6 — FREE_ACCESS는 예약 개념이 없어 price·capacity를 서버에서 강제로 비운다(클라이언트 값 무시).
function normalizePricing(input: { pricingType: ProgramResponse['pricingType']; price: number; capacity?: number }) {
  if (input.pricingType === 'FREE_ACCESS') return { price: 0, capacity: undefined };
  return { price: input.price, capacity: input.capacity };
}

export function toProgramResponse(row: Program): ProgramResponse {
  return {
    id: row.id,
    branchId: row.branchId,
    facilityId: row.facilityId ?? undefined,
    instructorId: row.instructorId ?? undefined,
    name: row.name,
    category: row.category,
    ageGroup: row.ageGroup,
    description: row.description ?? undefined,
    pricingType: row.pricingType,
    price: row.price,
    capacity: row.capacity ?? undefined,
    ptPackageSessions: row.ptPackageSessions ?? undefined,
    status: row.status,
    startDate: toKstDateString(row.startDate),
    endDate: row.endDate ? toKstDateString(row.endDate) : undefined,
  };
}

function toSlotResponse(row: ScheduleSlot): ScheduleSlotResponse {
  return {
    id: row.id,
    programId: row.programId,
    date: toKstDateString(row.date),
    startTime: row.startTime,
    endTime: row.endTime,
    capacity: row.capacity,
  };
}

/** 지금(KST) 이후에 시작하는 회차 — 내일 이후 전부 + 오늘 중 시작 시각이 지나지 않은 것("HH:mm" 문자열 비교). */
function upcomingSlotWhere(): Prisma.ScheduleSlotWhereInput {
  const today = todayKst();
  const { hours, minutes } = kstHoursMinutes(new Date());
  const now = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`;
  return { OR: [{ date: { gt: dateOf(today) } }, { date: dateOf(today), startTime: { gt: now } }] };
}

function toView(
  row: Program & {
    branch: { name: string };
    instructor: { name: string; specialty: string | null; bio: string | null } | null;
  },
): ProgramView {
  return {
    ...toProgramResponse(row),
    branchName: row.branch.name,
    instructorName: row.instructor?.name,
    instructorSpecialty: row.instructor?.specialty ?? undefined,
    instructorBio: row.instructor?.bio ?? undefined,
  };
}
