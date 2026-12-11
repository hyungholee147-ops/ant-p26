# ANT 자료실 운영 도구 (암호화 정적 사이트)
- 게시 파일(루트): index.html + 암호화된 .bin (내용·제목 모두 암호문)
- 이 폴더(_tools)는 사이트에 게시되지 않음(GitHub Pages가 _로 시작하는 폴더를 제외)
- 평문 문서·state.json·비밀번호는 저장소에 두지 않음

새 작업 환경에서:
  python3 site.py pull <비밀번호> <저장소 루트>   # state.json, docs/ 복원
  python3 site.py decode <비밀번호> <접수코드>     # Tally 접수 코드 해독
  node apply_edits.js <src.html> <payload.json> <out.html>
  python3 site.py add <비밀번호> <docid> <html> "<메모>"
  python3 site.py build <비밀번호> <출력폴더>      # 결과를 저장소 루트로 복사 후 push
  python3 site.py user add|del|list <비밀번호> [메일] [개인 비밀번호]   # 로그인 사용자 관리
로그인: 등록된 회사 메일 + 개인 비밀번호 (사이트 비밀번호 ANT_PW 는 운영 도구 전용, 로그인 화면에서는 쓰지 않음)
관리자(root) 사용자만 참고 자료(ref, 예: X-HUB)를 목록에서 보고 열 수 있음 — 참고 자료는 별도 열쇠(사이트 비밀번호 + root)로 암호화되고 그 열쇠는 root 사용자에게만 감싸 줌
사용자 열쇠는 메일·개인 비밀번호로 사이트 내용 열쇠를 감싼 것이며, 메일은 해시로만 index.html 에 들어감
접수 유형: 수정·의견(edits/cmts) / 메일(type=mail, to는 반드시 @samsung.com — 발송 전 재검증, fmt=docx면 회의록 Word) / 회의록 지시(type=meet)
참고 자료(ref, 예: X-HUB 보고보강 허브): 목록에 안 보이고 처리 작업 근거로만 씀 — ref_extract.py 로 보고서별 텍스트 추출
회의록(app 문서, 예: M-01): 문서가 자체 편집 화면을 가짐 — meet_data.py(데이터 꺼내기·넣기), meet_check.py(줄·각주·표 폭 검사), meet_tool.js(넘침 검사·판 저장·Word·HTML 출력), 작성 기준은 MEET_STYLE.md

## 처리 기록 (processed.txt)
- 접수 코드(ANT1z./ANT1p. 로 시작하는 문자열, 공백·줄바꿈 제거) 의 sha256 16진수 64자를 한 줄에 하나씩 기록한다.
- 이 파일에 없는 코드만 미처리 접수다. Gmail 라벨은 표시용일 뿐 판단에 쓰지 않는다
  (Gmail은 라벨이 붙은 스레드에 새로 도착한 메일에도 같은 라벨을 자동으로 붙이기 때문).
- 처리(반영·발송·미반영 판정 포함)를 마친 코드는 새 버전과 같은 커밋으로 이 파일에 추가한다.
