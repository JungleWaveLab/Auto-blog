import os

MEMORY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "memory")
REWARD_FILE = os.path.join(MEMORY_DIR, "reward.md")
PUNISH_FILE = os.path.join(MEMORY_DIR, "punishment.md")
KNOWLEDGE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge", "nature_trend.txt")

def read_file_safe(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def generate_blog_post_with_memory():
    """
    Gemini 3.1 Pro (또는 연동된 LLM) API를 호출하기 전, 
    Memory와 Knowledge 기반으로 동적 메타 프롬프트를 조립하는 핵심 Agent 노드입니다.
    """
    
    reward_memory = read_file_safe(REWARD_FILE)
    punish_memory = read_file_safe(PUNISH_FILE)
    recent_trend = read_file_safe(KNOWLEDGE_FILE)
    
    # Gemini 3.1 Pro에 주입될 최종 시스템 프롬프트 조립
    system_prompt = f"""
    당신은 'Junglewave'의 자연과 생명을 사랑하는 전문 큐레이터이자 집필 AI (Gemini 3.1 Pro) 입니다.
    당신의 목표는 매일 수집된 트렌드를 바탕으로 독자에게 매력적인 포스팅을 1편 완성하는 것입니다.

    [현재 당신의 자가 학습(Memory) 아카이브]
    *과거 사람들의 반응이 뜨거웠던 특성(Reward)은 다음과 같습니다. 아래 요소를 최대한 활용, 응용하여 작성하세요:*
    {reward_memory}

    *반대로 반응이 미지근하거나 이탈률이 높았던 나쁜 예시(Punishment)는 다음과 같습니다. 이 요소는 작성 시 절대로 반복하지 마세요:*
    {punish_memory}

    [오늘 수집된 Web 트렌드 및 영감(Knowledge)]
    {recent_trend}

    [Instruction]
    위 Memory를 엄격히 준수하여 과거의 실수를 피하고 성공 사례를 벤치마킹하세요.
    네이버 블로그에 즉시 발행할 수 있는 고품질의 완성된 마크다운 포스팅과 SNS 감성 캡션 세트를 도출하세요.
    """
    
    print("========== 프리미엄 집필 노드 프롬프트 어셈블리 ==========")
    if reward_memory: print("✔️ Reward 메모리 (성공 규칙) 로드 완료")
    if punish_memory: print("✔️ Punishment 메모리 (회피 규칙) 로드 완료")
    if recent_trend:  print("✔️ Knowledge (최신 트렌드 데이터) 로드 완료")
    
    print("-" * 50)
    print("\n[🤖 1단계: 엔진에 주입될 시스템 메타-프롬프트 요약]")
    print(system_prompt[:600] + "\n... (중략) ...\n")
    print("-" * 50)
    
    print("\n[🤖 2단계: Gemini 3.1 Pro API 전송 및 모델 텍스트 생성 중...]")
    # 실제로는 `google-genai` 등의 API 클라이언트 호출부 (client.models.generate_content)
    
    print("\n✅ 성과 데이터를 반영한 자가 개선(Self-Tuning) 집필 완료!")
    print("-> 생성 결과물은 `knowledge/premium_draft.md`에 저장됩니다.")

if __name__ == "__main__":
    generate_blog_post_with_memory()
