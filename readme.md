# 재경부 HR Navigator

공무원이 업무 이력과 성과를 구조화해 누적 관리하고, 공적조서·근무성적평가서·CV 초안까지 AI로 자동 생성할 수 있도록 지원하는 **Streamlit 기반 경력관리 서비스**입니다.

---

## 핵심 기능

| 페이지 | 설명 |
|--------|------|
| **내 정보 (대시보드)** | 경력 타임라인, AI 강점 분석(레이더 차트), 추천 커리어 패스, 챗봇 어시스턴트 |
| **이력 입력 어시스턴트** | 구조화된 업무 카드·성과 메모 입력, AI 문장 보조, 자동수집 후보 반영 |
| **맞춤형 이력 문서 생성기** | 공적조서 / 근무성적평가서 / CV(영문·한글) 초안을 GPT로 생성 후 DOCX 다운로드 |
| **관리자 페이지** | 실·국/과 단위 과원 현황 조회, 검색·정렬, CSV/엑셀 다운로드 |

## 기술 스택

- **Frontend/App**: Streamlit
- **Backend DB**: Supabase (Postgres) — mock 모드 지원
- **AI**: OpenAI API (GPT-4o-mini)
- **시각화**: Plotly
- **문서 생성**: python-docx
- **외부 API**: Naver News API, Perplexity API

---

## 빠른 시작

### 1. 사전 요구사항

- Python 3.11+
- (선택) Supabase 프로젝트 — 없으면 mock 데이터로 실행 가능

### 2. 설치

```bash
git clone <repository-url>
cd hr_navigator_webapp_starter
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. 환경변수 설정

```bash
cp .env.example .env
```

`.env` 파일을 열어 실제 API 키를 입력합니다.

| 변수 | 필수 | 설명 |
|------|:----:|------|
| `OPENAI_API_KEY` | O | OpenAI API 키 (문서 생성·챗봇에 사용) |
| `SUPABASE_URL` | △ | Supabase 프로젝트 URL |
| `SUPABASE_ANON_KEY` | △ | Supabase anon 키 |
| `USE_SUPABASE` | - | `true`면 Supabase 사용, `false`면 mock 데이터 (기본값: `false`) |
| `NAVER_CLIENT_ID` | - | Naver 뉴스 검색 API |
| `NAVER_CLIENT_SECRET` | - | Naver 뉴스 검색 API |
| `PERPLEXITY_API_KEY` | - | Perplexity API |

### 4. 실행

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 로 접속합니다.

---

## 프로젝트 구조

```
hr_navigator_webapp_starter/
├── app.py                          # 진입점 (페이지 네비게이션)
├── pages/
│   ├── my_page.py                  # 메인 대시보드
│   ├── 1_입력_어시스턴트.py          # 이력 입력 + AI 보조
│   ├── 2_문서_생성기.py             # GPT 문서 생성 + DOCX 다운로드
│   └── 3_관리자_페이지.py           # 관리자 과원 현황
├── components/                     # UI 컴포넌트
│   ├── assistant_panel.py          # 챗봇 어시스턴트
│   ├── branding.py                 # 로고·타이틀
│   ├── candidate_items.py          # 자동수집 후보 카드
│   ├── profile_header.py           # 데모 사용자 선택
│   ├── profile_summary_card.py     # 프로필 요약
│   ├── radar_chart.py              # Plotly 레이더 차트
│   ├── recommendation_preview.py   # 추천 커리어 카드
│   └── timeline_preview.py         # 경력 타임라인
├── services/                       # 비즈니스 로직 계층
│   ├── supabase_client.py          # Supabase 연결 관리
│   ├── employee_service.py         # 직원·경력·메모 CRUD
│   ├── analysis_service.py         # 강점 분석 조회
│   ├── recommendation_service.py   # 추천 조회
│   ├── candidate_service.py        # 자동수집 후보 관리
│   ├── document_service.py         # 문서 생성·저장
│   ├── document_ai_service.py      # GPT 기반 문서 양식 생성
│   ├── docx_template_service.py    # DOCX 파일 빌더
│   ├── assistant_service.py        # 챗봇 응답 생성 (GPT + 규칙 기반)
│   └── admin_service.py            # 관리자 조직 조회
├── utils/
│   ├── constants.py                # 상수·enum
│   ├── mock_loader.py              # 데모 mock 데이터
│   └── formatters.py               # UI 포매터
├── scripts/                        # 데이터 시드·전처리 스크립트
├── tests/                          # 단위 테스트
├── requirements.txt                # 의존성 (버전 고정)
├── pyproject.toml                  # Poetry 설정
├── .env.example                    # 환경변수 템플릿
└── .gitignore
```

---

## 아키텍처

```
[Streamlit Pages] → [Components] → [Services] → [Supabase / Mock DB]
                                        ↕
                                  [OpenAI API]
```

- **Services 계층**이 Supabase와 mock 데이터를 추상화하여, `USE_SUPABASE` 플래그 하나로 전환 가능
- Supabase 연결 실패 시 자동으로 mock 데이터로 fallback
- AI 기능(문서 생성, 챗봇, 문장 보조)은 OpenAI API 키 없이도 fallback 응답 제공

---

## 테스트

```bash
python -m pytest tests/ -v
```

---

## Streamlit Community Cloud 배포

1. **GitHub에 푸시** — `.env`는 `.gitignore`에 있으므로 저장소에 올라가지 않습니다. 로컬 `.env` 내용은 클라우드 **Secrets**에만 넣습니다.
2. [Streamlit Community Cloud](https://share.streamlit.io/)에 GitHub로 로그인한 뒤 **Create app** → 해당 레포지토리·브랜치 선택.
3. **Main file path**에 `app.py`를 지정합니다 (`streamlit_app.py`는 `app.py`를 호출하는 선택용 엔트리입니다).
4. 앱 **Settings → Secrets**에 아래처럼 TOML 형식으로 입력합니다 (이름은 `.env`와 동일).

```toml
OPENAI_API_KEY = "여기에_실제_키"
OPENAI_MODEL = "gpt-4o-mini"
USE_SUPABASE = "false"
```

Supabase를 쓰는 경우에만 `SUPABASE_URL`, `SUPABASE_ANON_KEY`를 추가하고 `USE_SUPABASE = "true"`로 설정합니다.

---

## 라이선스

이 프로젝트는 교육 목적으로 제작되었습니다.
