import os
import json
from datetime import datetime, timedelta

MEMORY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "memory")
REWARD_FILE = os.path.join(MEMORY_DIR, "reward.md")
PUNISH_FILE = os.path.join(MEMORY_DIR, "punishment.md")

os.makedirs(MEMORY_DIR, exist_ok=True)

def analyze_post_performance(post_data, views, likes):
    """
    발행일로부터 일주일이 지난 포스팅의 URL을 추적하여 조회수/공감을 분석, 
    그 피드백을 Reward/Punishment 파일에 기록합니다.
    (실무에서는 셀레니움 등 브라우저 자동화 툴이나 애널리틱스 연동 활용)
    """
    
    # 임의의 성공/실패 기준 (조회수 500 돌파 OR 공감 50개 이상)
    is_success = views >= 500 or likes >= 50
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_entry = f"\n- [{date_str}] url: {post_data['url']} | Keyword: {post_data['keyword']} | Tone: {post_data['tone']} => (Views: {views}, Likes: {likes})"
    
    if is_success:
        print(f"🎉 성공적인 포스트 감지! Reward 메모리를 강화합니다. ({post_data['url']})")
        append_memory(REWARD_FILE, log_entry)
        update_summary(REWARD_FILE, post_data, "잘 작동했던 작법")
    else:
        print(f"📉 실적이 저조합니다. Punishment 메모리에 페널티를 기록합니다. ({post_data['url']})")
        append_memory(PUNISH_FILE, log_entry)
        update_summary(PUNISH_FILE, post_data, "절대 피해야 할 패턴")

def append_memory(file_path, text):
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(text)

def update_summary(file_path, post_data, context):
    """(심화) 실제로는 LLM을 한 번 더 호출해서 새 트렌드에 맞게 상단 개요를 요약/수정할 수 있습니다."""
    pass

if __name__ == "__main__":
    print("========== 자가 학습 Memory 노드 분석 시작 ==========")
    
    # 가상의 일주일 전 발행 포스팅 크롤링 데이터
    dummy_post_1 = {"url": "https://blog.naver.com/junglewave/1", "keyword": "비바리움 폭포 만들기", "tone": "호기심, 신비로움"}
    dummy_post_2 = {"url": "https://blog.naver.com/junglewave/2", "keyword": "플라다리움 여과재 종류", "tone": "딱딱한 학술 정보 위주"}
    
    # 성과 데이터 피드백 루프 시뮬레이션
    analyze_post_performance(dummy_post_1, views=1200, likes=150) # 성공 케이스 (Reward로 분기)
    analyze_post_performance(dummy_post_2, views=45, likes=2)     # 실패 케이스 (Punishment로 분기)
    
    print("========== 🧠 Memory 파일 업데이트 완료 ==========")
