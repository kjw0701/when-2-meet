# WHEN 2 MEET

여러 사람의 주간 일정을 한 컴퓨터에서 입력하고 모두가 만날 수 있는 시간을 찾는 Streamlit 앱입니다.

## 로컬에서 실행

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 사용 방법

1. 왼쪽에서 참여자 이름을 수정하거나 사람을 추가합니다.
2. 일정 입력 탭에서 사람을 고르고 가능한 시간은 체크하고, 바쁜 시간과 수면 시간은 체크 해제합니다. 빠른 일괄 설정에서 요일과 시간 범위를 한 번에 바꿀 수 있습니다.
3. 만날 시간 찾기 탭에서 공통 시간을 확인합니다.

시간표는 월요일부터 일요일까지 30분 단위입니다. 최소 만남 시간은 왼쪽 메뉴에서 정할 수 있습니다. 입력 내용은 브라우저 세션에만 유지되며 앱 서버나 파일에 저장하지 않습니다.

## GitHub에 올리기

저장소 루트에 `app.py`, `app_v2.py`, `requirements.txt`, `README.md`, `.gitignore`를 커밋합니다. `.streamlit/secrets.toml`, `.env` 파일, 가상환경, 개인 일정 파일은 커밋하지 마세요.

```bash
git init
git add app.py app_v2.py requirements.txt README.md .gitignore
git commit -m "Build WHEN 2 MEET Streamlit app"
git branch -M master
git remote add origin https://github.com/<계정>/<저장소>.git
git push -u origin master
```

## Streamlit Community Cloud 배포

1. GitHub 저장소를 만들고 위 파일을 기본 브랜치에 올립니다.
2. Streamlit Community Cloud에서 **Create app**을 선택합니다.
3. 저장소, 브랜치(`master`), 메인 파일 경로(`app.py`)를 지정해 배포합니다.

이 앱은 외부 API 키나 비밀 설정을 사용하지 않습니다.
