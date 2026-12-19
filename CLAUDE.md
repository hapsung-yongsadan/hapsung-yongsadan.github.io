# 합성용사단 (hapsung-yongsadan.github.io)

랜덤영웅대전에서 영감을 받은 방치형 합성 RPG. 운영자는 그니(코딩 비전공, 한국어로만 소통). GitHub Pages로 배포되고, main에 푸시하면 1~2분 뒤 반영된다. 이 파일도 공개 주소로 열리니 비밀번호·키·개인정보는 적지 않는다.

## 폴더
- `index.html` + `Build/`: Unity WebGL 빌드(약 44MB). 원본 Unity 프로젝트는 그니님 맥북에 있고, 여기 파일은 빌드 결과물이라 직접 고치지 않는다.
- `hapsung2d/`: 현재 주력인 2D 웹 버전. `index.html` 한 파일(약 2,700줄)에 게임 전체, `admin.html`은 관리자 페이지.
- `lumiere/`: 새 게임 "루미에르 온라인" (다크 판타지 액션 RPG · 디아블로식 장비·미확인 감정 · 신수 키우기). `index.html` 한 파일 + `assets/`(CC0 도트 그림 아틀라스: 0x72 DungeonTileset II, Pixel-boy 아이템). 저장은 기기(localStorage `lumi_save_s1`, 베타 때 `lumi_save_v2`) + 서버(Firebase 프로젝트 `lumiere-online-e0a53`, 익명 로그인·구글 로그인). 저장 구조를 바꾸기 전에는 먼저 그니님께 확인한다.
  - 루미에르 작업을 시작할 때는 `lumiere/DECISIONS.md`(근님이 정한 것)와 `lumiere/MAP.md`(코드 목차)부터 보고, `index.html`은 통째로 읽지 말고 grep으로 필요한 구역만 읽는다.
- `chuljo/`: 방치형 낚시 게임 "오늘도 출조" 웹 시제품. 원본 코드는 이 저장소가 아니라 따로 관리하고(`game-src/`를 빌드해 나온 `index.html` 한 파일), 여기에는 빌드 결과만 올린다. 저장은 기기(localStorage `nakshigwang_v1`)만.
- `bunker/`, `proto2d/`, `pyochang/`, `rpgtest/`: 화면·기능 시안. 따로 말하지 않으면 건드리지 않는다.
- `ref/`: 참고 이미지.

## 서버
- `hapsung2d`는 Firebase 프로젝트 `brogame-24c11`의 Firestore를 REST로 쓰고, 로그인은 익명 계정 + 토큰 갱신 방식이다.
- 저장 구조(컬렉션 이름, 필드)를 바꾸면 기존 플레이어 데이터가 깨질 수 있으니, 바꾸기 전에 먼저 그니님께 확인한다.

## 작업 방식
- 큰 기능은 코드를 쓰기 전에 계획부터 보여주고 승인받는다.
- 고친 뒤에는 브라우저로 열어 화면을 직접 확인하고 마무리한다. 문법 검사만으로 끝내지 않는다.
- 모바일 세로 화면(아이폰)이 기준이다.
- 커밋 메시지는 한국어로, 무엇을 바꿨는지 한 줄로.
- 수정은 미리 해 두고 커밋만 쌓아 둔다. 배포(main 푸시)는 그니님이 말할 때 모아서 한 번에.
- 확률·보상 수치는 희소성이 중요하다. 올리는 쪽으로 바꿀 때는 먼저 확인한다.
