# Junglewave Auto Blog Pipeline

이 프로젝트는 글로벌 비바리움 및 플랜테리어 영감을 자동으로 수집하고, 네이버 블로그 포스팅과 인스타그램 릴스를 생성 및 발행하며, 과거의 성과를 스스로 학습하여 점점 진화하는 **자가 학습형 자동화 에이전트 파이프라인**입니다.

## 🚀 파이프라인 핵심 노드 구성
오늘 저(Gemini/Antigravity)와 함께 채팅으로 구축한 핵심 파이프라인 코드 및 메모리 구조입니다. 다른 컴퓨터에서 작업하실 때 이 문서를 참고하여 파이프라인을 이어나가시면 됩니다.

### 1. 지식 & 영감 아카이브 (`knowledge/`)
- `nature_trend.txt`: [Sourcing] 전 세계 핀터레스트, 비바리움 포럼 등에서 수집된 오늘의 트렌드 텍스트 및 이미지 메타데이터
- `premium_draft.md`: [Generating] Gemini 3.1 Pro 큐레이터 페르소나가 생성한 고품질 네이버 블로그 마크다운 초안 및 인스타 캡션

### 2. 성과 기반 자가 학습 메모리 (`memory/`)
- `reward.md`: 조회수 및 공감 수가 기준치 이상인 성공적인 포스팅의 패턴(강화해야 할 키워드, 문체 등) 기록
- `punishment.md`: 반응이 저조했던 실패 패턴(절대 피해야 할 키워드, 지루한 문법 등) 기록

### 3. 마이크로 자동화 노드 스크립트 (`scripts/`)
- `premium_writer_node.py`: [지능화 핵심] Gemini 3.1 Pro가 글을 쓰기 직전, `memory/`의 피드백을 먼저 읽어들여 프롬프트를 스스로 튜닝하고 글을 완성하는 래퍼(Wrapper) 
- `memory_node.py`: 포스팅 1주일 후의 반응(조회수, 공감)을 수집해 시스템이 잘하고 있는지 학습시키는 Reward/Punishment 기록 노드
- `naver_auto_publisher.py`: 완성된 `premium_draft.md`를 단기 Access Token/Refresh Token 자동 갱신을 통해 네이버 블로그에 즉시 '전체 공개' 발행하는 업로드 노드
- `video_creator_node.py`: 파이썬 `MoviePy`를 활용, AI 비디오 소스 위에 숏폼 영상용 자막 텍스트와 애니메이션을 타임라인에 맞추어 자동 오버레이 렌더링하는 노드

### 4. 출력 및 배포 준비 (`output/`)
- `sns_plan.md`: 릴스 대본 기획안 및 해시태그 원본
- `output/reels/`: (gitignore 제외 처리됨) 최종 완성된 비디오 `.mp4` 렌더링 산출물이 저장되는 곳

## ⚠️ 다른 컴퓨터에서 셋업하는 방법 (Getting Started)
1. **GitHub Clone**: 새로운 컴퓨터에서 이 레포지토리를 다운로드(Clone) 받습니다.
2. **`.env` 파일 생성**: 보안상의 이유로 `.env`는 깃허브에 올라가지 않습니다! 따라서 새로운 컴퓨터에서 프로젝트 폴더 바로 아래에 `.env` 파일을 직접 만들고 다음 키를 채워 넣으셔야 합니다.
   ```env
   NAVER_CLIENT_ID="내_네이버_클라이언트_아이디"
   NAVER_CLIENT_SECRET="내_네이버_시크릿"
   NAVER_BLOG_ID="내_네이버_블로그아이디"
   # 아래는 자동 생성 및 갱신됨
   # NAVER_ACCESS_TOKEN="..." 
   # NAVER_REFRESH_TOKEN="..."
   ```
3. **의존성 모듈 설치**:
   ```bash
   pip install python-dotenv requests moviepy
   ```
4. **ImageMagick 설치**: 영상에 자막을 입히기 위해 Windows 용 ImageMagick을 설치하고 환경 변수를 등록해야 정상적으로 비디오 노드가 동작합니다.
