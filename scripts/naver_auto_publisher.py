import os
import sys
import json
import urllib.parse
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

# python-dotenv 라이브러리가 필요합니다. (pip install python-dotenv)
try:
    from dotenv import load_dotenv, set_key
except ImportError:
    print("python-dotenv 모듈이 설치되어 있지 않습니다. 터미널에서 'pip install python-dotenv'를 실행해주세요.")
    sys.exit(1)

# env 경로 설정 (루트 디렉토리 기준)
ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(ENV_PATH)

CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")
BLOG_ID = os.getenv("NAVER_BLOG_ID")

REDIRECT_URI = "http://localhost:8080/login/oauth2/code/naver"
STATE = "JUNGLEWAVE_STATE"

class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        
        parsed_path = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed_path.query)
        
        if "code" in query:
            self.server.auth_code = query["code"][0]
            self.wfile.write(b"<h1>[Junglewave] 인증이 완료되었습니다!</h1><p>이제 이 창을 닫고 터미널을 확인해주세요.</p>")
        else:
            self.wfile.write(b"<h1>인증 실패</h1><p>코드를 받지 못했습니다.</p>")

def get_tokens_and_save():
    """웹 브라우저를 열어 최초 인증 엑세스/리프레시 토큰을 발급받습니다."""
    auth_url = f"https://nid.naver.com/oauth2.0/authorize?response_type=code&client_id={CLIENT_ID}&redirect_uri={urllib.parse.quote(REDIRECT_URI)}&state={STATE}"
    print(f"\n[1] 네이버 로그인 페이지로 이동합니다...\n(브라우저가 열리면 로그인 및 동의를 진행해주세요.)\nURL: {auth_url}")
    
    webbrowser.open(auth_url)
    
    server = HTTPServer(('localhost', 8080), OAuthHandler)
    server.handle_request()  # 요청이 올 때까지 대기
    
    auth_code = getattr(server, 'auth_code', None)
    if not auth_code:
        print("인증 코드를 가져오지 못했습니다.")
        return False
        
    print("\n[2] 인증 코드를 성공적으로 받았습니다! 토큰을 요청합니다...")
    
    # 토큰 요청
    token_url = f"https://nid.naver.com/oauth2.0/token?grant_type=authorization_code&client_id={CLIENT_ID}&client_secret={CLIENT_SECRET}&redirect_uri={urllib.parse.quote(REDIRECT_URI)}&code={auth_code}&state={STATE}"
    
    req = Request(token_url)
    try:
        response = urlopen(req)
        rescode = response.getcode()
        if rescode == 200:
            response_body = response.read()
            data = json.loads(response_body.decode('utf-8'))
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            
            # .env 파일에 저장
            if not os.path.exists(ENV_PATH):
                open(ENV_PATH, 'a').close() # 파일 없으면 생성
                
            set_key(ENV_PATH, "NAVER_ACCESS_TOKEN", access_token)
            set_key(ENV_PATH, "NAVER_REFRESH_TOKEN", refresh_token)
            
            print("[3] Access Token과 Refresh Token이 .env에 안전하게 저장되었습니다.")
            return access_token
    except HTTPError as e:
        print(f"토큰 발급 실패: {e}")
        return None

def refresh_access_token():
    """저장된 리프레시 토큰을 사용하여 엑세스 토큰을 갱신합니다."""
    refresh_token = os.getenv("NAVER_REFRESH_TOKEN")
    if not refresh_token:
        print("Refresh Token이 없습니다. 초기 인증을 먼저 진행해야 합니다.")
        return None
        
    print("\n[*] Access Token 갱신(Refresh) 시도 중...")
    token_url = f"https://nid.naver.com/oauth2.0/token?grant_type=refresh_token&client_id={CLIENT_ID}&client_secret={CLIENT_SECRET}&refresh_token={refresh_token}"
    
    req = Request(token_url)
    try:
        response = urlopen(req)
        if response.getcode() == 200:
            data = json.loads(response.read().decode('utf-8'))
            new_access_token = data.get("access_token")
            
            # 갱신된 토큰을 .env에 덮어쓰기
            set_key(ENV_PATH, "NAVER_ACCESS_TOKEN", new_access_token)
            print("=> 새로운 Access Token이 .env에 성공적으로 갱신되었습니다.")
            return new_access_token
    except HTTPError as e:
         print(f"토큰 갱신 실패. 재인증이 필요할 수 있습니다: {e}")
         return None

def publish_to_naver_blog(access_token, title, content):
    """네이버 OpenAPI를 사용하여 블로그에 전체 공개로 즉시 발행합니다."""
    # OpenAPI 스펙상 writePost.json은 기본적으로 등록된 블로그에 새 글을 발행합니다.
    url = "https://openapi.naver.com/blog/writePost.json"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    data = urllib.parse.urlencode({
        "title": title,
        "contents": content
    }).encode('utf-8')

    print(f"\n[4] 포스팅을 전체 공개로 즉시 발행 시도 중... (블로그 ID: {BLOG_ID})")
    req = Request(url, headers=headers, data=data)
    
    try:
        response = urlopen(req)
        if response.getcode() == 200:
            print("🚀 네이버 블로그 [전체 공개] 발행 완료! 성공적으로 포스팅되었습니다.")
            return True
    except HTTPError as e:
        error_msg = e.read().decode('utf-8')
        print(f"포스팅 실패 (Error {e.code}): {error_msg}")
        
        # 401 에러(토큰 만료)일 경우 리프레시 후 재시도를 위한 플래그 반환
        if e.code == 401:
            return "EXPIRED"
        return False

if __name__ == "__main__":
    print("========== Junglewave Naver Auto Publisher ==========")
    if not CLIENT_ID or not CLIENT_SECRET or not BLOG_ID:
        print("💡 [사전 준비 안내]")
        print("1. 네이버 개발자 센터(developers.naver.com)에서 애플리케이션 등록")
        print("2. '블로그(블로그 쓰기)' API 활성화 및 콜백 URL(http://localhost:8080/login/oauth2/code/naver) 등록")
        print("3. `.env` 파일에 NAVER_CLIENT_ID, NAVER_CLIENT_SECRET, NAVER_BLOG_ID 입력\n")
        print("-> 정보 입력 후 다시 실행해 주세요!")
        sys.exit(0)

    # 1. 엑세스 토큰 확인
    access_token = os.getenv("NAVER_ACCESS_TOKEN")
    
    if not access_token:
        access_token = get_tokens_and_save()
        if not access_token:
            sys.exit(1) # 인증 중단 시 종료
            
    # 2. 포스팅 원고 로드
    try:
         with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge", "premium_draft.md"), "r", encoding="utf-8") as f:
             content = f.read()
    except FileNotFoundError:
         content = "임시 작성된 정글웨이브 블로그 내용입니다. (아직 premium_draft.md가 없습니다.)"
         
    title = "[정글웨이브 큐레이션] 회색 도시의 방 한 칸, 진짜 정글로 뒤바뀌는 경이로운 마법"

    # 3. 전체 공개 발행 시도
    result = publish_to_naver_blog(access_token, title, content)
    
    # 4. 토큰 만료시 리프레시 후 1회 재시도
    if result == "EXPIRED":
        print("Access Token이 만료되었습니다. 자동 갱신을 진행합니다...")
        new_token = refresh_access_token()
        if new_token:
            result = publish_to_naver_blog(new_token, title, content)
        else:
            print("오류: Access Token 갱신에 실패하여, 브라우저 재인증을 위해 토큰 관련 코드를 삭제하거나 초기화해주세요.")

    if result is True:
         print("========== 모든 작업이 정상적으로 완료되었습니다. ==========")
