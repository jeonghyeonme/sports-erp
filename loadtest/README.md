# 부하테스트 (k6)

> **지금 쓰는 것은 `k6-lambda.js`다**(AWS Lambda Function URL 직접 — S1 로그인 몰림·S2 50 rps 조회(부하)·S3 300 rps 과부하(스트레스)·S4 회복(S3 직후 50 rps, 30초 뒤부터 S2 기준), 실행법은 파일 머리 주석). 약 11분 30초. 결과: 2026-10-04 [D42](../docs/decisions/D42.md)·[log/056](../docs/log/2026-W40.md#056), 2026-10-12 운영 재측정 [D50](../docs/decisions/D50.md)·[log/109](../docs/log/2026-W42.md#109)(W 약 40ms, 과부하 실제 처리 약 80~90 rps). Lambda 서버 처리 시간은 CloudWatch Logs Insights(REPORT 줄)로 본다(`aws-lambda/README.md`).
> **2026-11-22 재측정 준비**([log/238](../docs/log/2026-W47.md#238)): S4(회복)와 조회 묶음 `-e MIX=current`(기본 — D50 뒤 생긴 처리 대기함·운영 실적 13개월·문서함·오늘 예약 4종을 더한 8종) | `legacy`(D50과 같은 4종, 지난 수치와 비교용)를 더했다. 시작 전 setup이 조회 묶음을 한 번씩 불러 200이 아니면 멈춘다. 사용자 PC에서 아래처럼 두 번 돌리고 출력 전체를 세션에 붙인다(배포 DB에 로그인 기록이 쌓인다 — 사용자 승인 2026-11-22).
>
> ```bash
> k6 run -e BASE_URL=<Function URL>/api/v1 -e ORIGIN_SECRET=<비밀값> loadtest/k6-lambda.js
> k6 run -e BASE_URL=<Function URL>/api/v1 -e ORIGIN_SECRET=<비밀값> -e MIX=legacy loadtest/k6-lambda.js
> ```
>
> Windows PowerShell(저장소 루트, 비밀값은 `aws-lambda/.env`에서 읽어 화면에 내지 않는다):
>
> ```powershell
> $SECRET = ((Get-Content aws-lambda\.env | Where-Object { $_ -match '^ORIGIN_SECRET=' }) -split '=', 2)[1].Trim().Trim("'", '"')
> $FURL = (aws lambda get-function-url-config --function-name sports-erp-api --qualifier live --profile sports-erp --query FunctionUrl --output text).Trim().TrimEnd('/')
> k6 run -e "BASE_URL=$FURL/api/v1" -e "ORIGIN_SECRET=$SECRET" loadtest/k6-lambda.js
> k6 run -e "BASE_URL=$FURL/api/v1" -e "ORIGIN_SECRET=$SECRET" -e MIX=legacy loadtest/k6-lambda.js
> ```
>
> **2026-11-22 결과**([log/239](../docs/log/2026-W47.md#239)): 두 묶음 모두 기준 12개 통과 — S2 성공 p95 약 69ms·거절 0, S3 실제 처리 약 99 rps·거절 p95 13ms·5xx 0, S4 30초 안 회복. D50의 순간 몰림 거절은 재현되지 않았다(원인 미확인). W는 CloudWatch로 다시 재지 않았다.
>
> Render 시절(2026-09-27)의 첫 부하 스크립트 `k6-scenarios.js`(login_ramp 0~40 VU · browse_ramp 0~100 VU)는 대상 서비스가 2026-10-06 일시정지돼 쓰지 않게 되어 2026-12-06 지웠다(git 이력에 남음, [log/260](../docs/log/2026-W49.md#260)). 당시 결과는 [D24](../docs/decisions/D24.md).
