---
description: 정글웨이브 숏폼 비디오(릴스) 자동 생성 파이프라인 워크플로우
---

# 정글웨이브 비디오 & 캡션 자동화 파이프라인

이 워크플로우는 AI(Google Veo 또는 서드파티 Video API)로 비디오를 생성하고, 파이선 MoviePy 라이브러리를 통해 자막(텍스트)을 자동으로 오버레이하여 최종 숏폼 MP4 파일을 도출하는 설계안입니다.

## 1. 사전 필수 구성 요소 (Requirements)
- **Python 패키지**: `moviepy`, `requests`
  ```bash
  pip install moviepy requests
  ```
- **ImageMagick**: MoviePy의 TextClip은 시스템에 설치된 ImageMagick 바이너리를 사용합니다. Windows의 경우 정식 설치 후 환경변수에 경로(`C:\Program Files\ImageMagick...`)가 등록되어야 합니다.
- **가용한 Video AI API 토큰**: Google Vertex AI (Veo), Luma DreamMachine, Runway 등의 API Key가 필요하며, `.env`를 통해 관리합니다.

## 2. 노드 파이프라인 구조

1. **아이디어 및 프롬프트 주입 노드** (`sns_plan.md` 기반)
   - 릴스 대본과 장면 연출 기획을 Video AI용 영문 프롬프트로 파싱.
   - 예: "9:16 vertical ratio slow pan of a hyper-realistic glowing paludarium..."

2. **Video Generation 연동 노드**
   - API를 통해 프롬프트를 POST.
   - 결과 Video URL을 폴링(Polling)하여 원본 MP4 비디오를 다운로드.
   - 저장 위치: `output/reels/raw_ai_vivarium.mp4`

3. **캡션 렌더링 노드 (MoviePy 합성)**
   - `scripts/video_creator_node.py` 모델을 호출.
   - 숏폼 포맷에 맞도록 (1080x1920) 리사이즈 및 크롭 처리.
   - 대본(`sns_plan.md`)의 각 시간 스탬프(Timeline)에 맞춰 `TextClip` 객체 생성.
   - `CompositeVideoClip`으로 병합 후 백그라운드 BGM(음향) 클립 추가.
   
4. **최종 출력 완료 및 배포 준비**
   - 최종 파일 디코딩 및 렌더링 시작 (`ffmpeg` 엔진 활용)
   - 렌더링이 완료된 숏폼 영상 저장.
   - 최종 위치: `output/reels/final_junglewave_reel.mp4`

## 3. 실행 방법 (현재 단계)
아직 Video AI의 직접 연동 키가 `.env`에 없으므로 다음과 같은 **Mock-up 테스트 환경**으로 수행할 수 있습니다.

// turbo
1. [테스트 폴더 만들기] output/reels 폴더를 생성합니다.
```bash
mkdir -p "output/reels"
```

2. 자신이 가지고 있는 임의의 8초 이상 세로형(9:16) 영상을 `output/reels/raw_ai_vivarium.mp4` 이름으로 넣습니다.
3. 파이썬 스크립트를 실행합니다.
```bash
python scripts/video_creator_node.py
```
4. 터미널 창에 렌더링 퍼센테이지가 진행되며, 잠시 후 자막이 완벽하게 입혀진 `final_junglewave_reel.mp4` 결과물이 생성됩니다.
