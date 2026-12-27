# AGENTS.md — cale-web

heycale.com 정적 사이트(GitHub Pages). 자세한 건 [README.md](README.md).

## 확인 방법
- 미리보기: `cd site && python3 -m http.server 8000`
- 일반 PR/main CI는 `python3 -B tools/test-check-site.py`, `python3 -B tools/check-site.py`, `python3 -B tools/test_app_links.py -v`, `node --test tools/test-errors.mjs tools/marketing-analytics.test.mjs`로 정적 사이트, app-link 입력, 오류 추적이 보내는 값과 선택적 웹 이용 통계 동의를 확인해요. 사이트/앱 링크 변경은 정확한 로컬 결과를 남겨요.
- `main` 머지는 배포하지 않아요. 서명된 현재 main 및 동일 SHA CI 성공을 확인한 뒤 `Deploy GitHub Pages` 수동 실행의 `source_sha`로 정확히 선택해요. 실제 배포 후 https://heycale.com 에서 확인.
- `.well-known/` 두 파일은 리다이렉트 없이 200이어야 해요(`curl -sI https://heycale.com/.well-known/assetlinks.json`).

## 자주 놓치는 것
- 페이지 글자를 바꾸면 `python3 tools/subset-fonts.py <cale-design>/fonts/pretendard`를 다시 돌려요. 안 하면 새 글자가 대체 폰트로 보여요.
- 개인정보처리방침·동의 문구는 **AI 모델이 아니라 제공사**(OpenAI, Anthropic, Google)를 적어요. 제공사를 더하면 방침 §4/§8을 먼저 고치고 cale-server `AI_CONSENT_VERSION`을 올려요. 정본: cale-server `docs/decisions/0014-ai-providers-and-consent.md`.
- 오류 추적(`site/assets/errors.js`)은 허용 목록에 있는 값만 보내요. 초대 코드가 주소에 들어가서 쿼리와 경로를 그대로 보내면 안 돼요.
- 캐릭터 이름은 Cale(케일), 일본어 ケイル. Kale 아님.
- 빼꼼 모양은 디자이너 원본 몸통만 써요(cale-design ADR 0002). 화면 캡처 원본은 cale-design `screens/ios`.
- Safari에서 `cale://`를 직접 부르지 않아요(앱 없으면 오류). 이유는 README "App links".

## 권한 경계
- 사이트 문구는 서버가 정하는 정책(가격, 보관 기간 등)과 맞아야 해요. 정책 정본은 cale-server `docs/decisions/`.
- 결정 기록은 이 레포에 따로 두지 않아요. 제품 결정은 cale-server, 디자인 결정은 cale-design `docs/decisions/`.
