import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")
NAVER_ACCESS_TOKEN = os.getenv("NAVER_ACCESS_TOKEN") # Required for Blog POST API
BLOG_ID = os.getenv("NAVER_BLOG_ID")

def upload_to_naver_blog_draft(title, content):
    """
    네이버 블로그 API를 통해 초안(임시저장) 상태로 글을 업로드합니다.
    주의: 현재 네이버 OpenAPI 스펙상 포스팅은 가능하나, API 키 발급 및 Access Token이 선행되어야 합니다.
    """
    if not all([NAVER_CLIENT_ID, NAVER_CLIENT_SECRET, NAVER_ACCESS_TOKEN, BLOG_ID]):
        print("Error: 네이버 API 인증 정보(.env)가 누락되었습니다.")
        print("-> NAVER_CLIENT_ID, NAVER_CLIENT_SECRET, NAVER_ACCESS_TOKEN, NAVER_BLOG_ID 를 설정해주세요.")
        return False

    url = f"https://openapi.naver.com/blog/writePost.json"
    
    headers = {
        "Authorization": f"Bearer {NAVER_ACCESS_TOKEN}"
    }
    
    data = {
        "title": title,
        "contents": content
    }

    print(f"[{title}] 블로그 임시 저장 업로드 시도 중...")
    
    response = requests.post(url, headers=headers, data=data)
    
    if response.status_code == 200:
        print("네이버 블로그 업로드 (임시저장) 성공!")
        return True
    else:
        print(f"업로드 실패: {response.status_code}")
        print(response.json())
        return False

if __name__ == "__main__":
    # 프리미엄 집필 노드에서 생성된 결과물 읽기
    try:
        with open("../knowledge/premium_draft.md", "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        content = "임시 작성된 정글웨이브 블로그 내용입니다."
        
    title = "[정글웨이브 큐레이션] 회색 도시의 방 한 칸, 진짜 정글로 뒤바뀌는 엉뚱하고 경이로운 마법"
    
    print("네이버 블로그 자동 업로드 노드 실행 중...")
    upload_to_naver_blog_draft(title, content)
