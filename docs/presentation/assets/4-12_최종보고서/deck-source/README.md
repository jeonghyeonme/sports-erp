# 최종 보고서 덱 — 생성 소스

구성안은 상위 문서 `4-12_최종보고서_슬라이드구성.md`.

- **게시된 덱:** https://claude.ai/artifact/QVicH2JbhRqNLSaysy3p46 (비공개 — 공유는 소유자가 Share 메뉴에서). 2026-12-08 1차본 30장.

```bash
cd docs/presentation/assets/4-12_최종보고서/deck-source
python3 viz/deck412.py deck-out   # deck-out/project/{deck.json, deck.css, slides/*.html}
```

- RFP 집계는 `docs/reference/요구사항추적표.md` §3에서 읽는다(52·7·0·3·10이 아니면 멈춘다). 부하 숫자는 13주차 `data/loadtest.json`, 표지 점 격자는 14주차 `deck-out/dots.svg`.
- 캡처는 새로 찍지 않았다 — 기존 20장(구성안 "캡처 출처" 표)을 아티팩트 자산으로 올렸고, 주소는 `deck412.py`의 `IMG`.
- 게시: `root`=`deck-out`, `file_path`=`project/deck.json`(순서·섹션을 바꿀 때만), 바뀐 슬라이드만 `files`로. 사용자가 편집기에서 고친 장이 있으면 게시된 파일을 먼저 읽고 그 위에 고친다 — 그 뒤로는 생성기로 덮어쓰지 않는다.
