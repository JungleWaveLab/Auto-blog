import os
import sys

try:
    from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
except ImportError:
    print("MoviePy 모듈이 설치되어 있지 않습니다. 터미널에서 'pip install moviepy'를 실행해주세요.")
    sys.exit(1)

# 주의: TextClip 사용을 위해 ImageMagick가 로컬에 설치되어 있어야 하며 환경변수에 등록되어야 합니다.

def generate_ai_video(prompt, output_path, duration=8.0):
    """
    [Google Veo / Luma / Runway 등 Video AI 생성 API 노드]
    입력된 프롬프트를 기반으로 8~10초 내외의 영상을 생성합니다.
    """
    print(f"🎬 Video AI 서버에 '텍스트->비디오' 생성을 요청합니다...\n프롬프트: {prompt}")
    print("⏳ (가상 진행) AI가 모델링, 렌더링을 처리 중입니다...")
    
    # 실제 API 연동 시 영상 바이너리를 다운로드받아 output_path에 저장하는 로직이 들어갑니다.
    if not os.path.exists(output_path):
        print(f"⚠️ 원본 AI 영상({output_path})이 없습니다. 테스트를 위해 임의의 mp4 파일을 이 경로에 준비해주세요.")
        return False
        
    print(f"✅ 원본 AI 비디오 다운로드 완료: {output_path}")
    return True

def overlay_subtitles_to_video(input_video_path, output_video_path):
    """
    생성된 영상 위에 MoviePy를 사용하여 시간에 맞춰 릴스용 텍스트 자막을 동기화하여 입힙니다.
    """
    print("✍️ 자막 오버레이 및 최종 영상 렌더링 시작...")
    try:
        # 1. 원본 비디오 로드
        video = VideoFileClip(input_video_path).resize(height=1920) # 숏폼 비율(9:16) 고려 (1080x1920)
        
        # 2. 텍스트 클립 생성 설정 (한글 폰트 환경에 맞게 변경)
        # 윈도우 기본 폰트인 맑은 고딕 사용
        font = 'Malgun-Gothic-Bold'
        
        # [0.0 - 3.0] 훅 구간 (sns_plan.md 참고)
        # 가독성을 위해 흰 텍스트 + 검은색 테두리
        txt1 = TextClip("내 방에 진짜 아마존을 들여놓았다 🌿", fontsize=60, color='white', font=font, stroke_color='black', stroke_width=2.5)
        txt1 = txt1.set_position('center').set_start(0.0).set_end(3.0).crossfadein(0.5).crossfadeout(0.2)

        # [3.0 - 5.5] 본론
        txt2 = TextClip("생명이 숨 쉬는 완벽한 힐링 존", fontsize=55, color='white', font=font, stroke_color='black', stroke_width=2)
        txt2 = txt2.set_position('center').set_start(3.0).set_end(5.5).crossfadein(0.3).crossfadeout(0.2)

        # [5.5 - 8.0] 반전/솔루션
        txt3 = TextClip("스스로 순환하는 똑똑한 자연", fontsize=55, color='white', font=font, stroke_color='black', stroke_width=2)
        txt3 = txt3.set_position('center').set_start(5.5).set_end(8.0).crossfadein(0.3).crossfadeout(0.2)

        # 3. 비디오 타임라인에 텍스트 클립 합성
        final_video = CompositeVideoClip([video, txt1, txt2, txt3])
        
        # 비디오 원본의 오디오는 유지하거나 BGM 오디오 클립을 따로 합성할 수 있습니다.
        
        # 4. 결과물 최종 내보내기 (ffmpeg)
        os.makedirs(os.path.dirname(output_video_path), exist_ok=True)
        print(f"진행 중: {output_video_path} 렌더링 (약간의 시간이 소요됩니다...)")
        
        final_video.write_videofile(output_video_path, fps=30, codec="libx264", audio_codec="aac")
        return True
    except Exception as e:
        print(f"❌ 영상 합성 중 에러 발생: {e}")
        return False

if __name__ == "__main__":
    print("========== Junglewave 자동 숏폼 영상 생성 노드 ==========")
    # 릴스 기획안을 바탕으로 한 비디오 생성 프롬프트
    PROMPT = "A mysterious, surreal, and hyper-realistic vivarium Paludarium inside a sleek modern room. Lush neon-toned biome, glowing moss, surreal misty waterfalls, tiny magical floating islands within the glass enclosure, hyper-detailed, magical nature, cinematic camera pan, 8k resolution, vertical 9:16 aspect ratio."
    
    BASE_VIDEO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "reels", "raw_ai_vivarium.mp4")
    FINAL_VIDEO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output", "reels", "final_junglewave_reel.mp4")
    
    # 릴스 폴더 생성
    os.makedirs(os.path.dirname(BASE_VIDEO), exist_ok=True)

    # 1. 비디오 생성 API 호출
    if generate_ai_video(PROMPT, BASE_VIDEO):
         # 2. 자막 렌더링 호출
         if overlay_subtitles_to_video(BASE_VIDEO, FINAL_VIDEO):
             print(f"\n🎉 숏폼 영상 자동화 완료! 최종 파일 경로: {FINAL_VIDEO}")
    else:
         print("\n📌 [안내] 실제 Video AI API가 연동되기 전입니다. 테스트를 원하시면 `output/reels/raw_ai_vivarium.mp4` 경로에 아무 세로형 비디오 원본을 넣고 스크립트를 재실행하세요.")
