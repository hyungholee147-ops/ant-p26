# 회의록(app 문서) 작성 기준 — 「ES사업부장 팀장 업무공유회」 보고

## 데이터 구조 (meet_data.py extract 로 꺼낸 JSON)
- S.cfg: 서식(본문 바탕체 14pt, 표 돋움체 12pt, 각주 8pt, 단락 앞 0 · 뒤 12pt) — 바꾸지 않는다.
- S.sessions[]: 회차 {id:'sYYYYMMDD', date:'YYYY-MM-DD', team, status, pages[], notes[], pins[], log[], versions[]}
- page {id, gap?, blocks[]}; block {id, t, text}  t: hdr([제목]) · sq(□) · dash(-) · dot(·) · txt · cap · tbl
  - text 는 mini-HTML(<b>, <u>, <span class="bn">), 줄바꿈은 \n (Enter로 나눈 줄 = Word에서 별도 단락)
  - tbl {cols:[{w(%),a}], rows:[[{text, rs?, cs?}|null]], head:1}
  - 아래에 각주가 붙는 문단은 sa(pt)로 각주 자리 확보: 각주 줄 수 n → (n-1)×14.5+12 (표 아래 각주는 16.6)
- note {id, a(붙는 블록 id), ln(블록 안 줄 번호), dx(mm, 틀 안 왼쪽 기준), dy(mm, 줄 위 기준 5.62 / 표는 null=자동), kind:'note', text}
  - 파란 각주 8pt, 줄 맨 앞 "* ", 이어지는 줄은 앞에 공백 2칸
- pin(의견) {n, text, st:'미처리'|'반영'|'보류', ctx, pg}
- 새 id 는 기존과 겹치지 않게(예: 'm' + 날짜 + 일련번호).
- 고친 곳마다 log 에 {ts, k:'수정', msg, bf, af} 를 남긴다. 지시 반영은 k:'지시', msg 에 지시 요지.

## 문체 · 서식
- 사내 보고서 개조식, 명사형 종결(~함, ~예정, ~中, ~추진). 구조: [영역 제목] → □ 과제 → - 내용 → · 세부.
- □ 제목은 한 줄로 짧게. 각 문단은 1~2줄. 두 줄이면 뜻이 끊기지 않는 곳에서 \n 으로 나누고 둘째 줄이 너무 짧지 않게.
- 숫자(일정 · 인원 · 금액 · M/Y)로 쓴다. 지시에 없는 사실 · 수치 · 일정 · 기관명은 지어내지 않는다(모르면 쓰지 않고 처리 결과에 「확인 필요」로 남김).
- 용어 통일: Proxima社 · Thea社 · KF社 · KFE · CPD · ITER · KSTAR · Track Record · BoP · EPC · 당사.
- 사용자가 준 문장을 그대로 옮기지 말고 보고서 문체와 표준 용어로 다듬는다. 작성 경위 · 출처 메모를 본문에 쓰지 않는다.
- 회사 기밀 계약(교토퓨저니어링 BCA) 세부 조건은 넣지 않는다.

## 분량 검사 (반드시 통과)
- python3 meet_check.py <json> <sid> 가 OK 여야 한다(줄 넘침 · 각주 폭 · 표 너비). 넘치면 문구를 줄인다(글자 크기 · 간격은 줄이지 않음).
- node meet_tool.js <html> <sid> 의 overflow 가 모두 false 여야 한다(쪽 넘침). 넘치면 내용을 줄이거나 쪽을 나눈다(page 추가). 표가 쪽 사이에서 잘리면 안 된다.
