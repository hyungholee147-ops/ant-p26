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
접수 유형: 수정·의견(edits/cmts) / 메일(type=mail, to는 반드시 @samsung.com — 발송 전 재검증)
