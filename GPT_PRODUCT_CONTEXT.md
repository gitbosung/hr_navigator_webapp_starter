# 재경부 HR Navigator — GPT용 제품 맥락 문서

이 파일은 **다른 GPT(또는 LLM) 세션에 상황을 공유**할 때 붙여넣기 위한 요약입니다. 코드베이스와 `readme.md`를 기준으로 작성했습니다.

---

## 1. 한 줄 정의

**공무원이 업무 이력·성과를 구조화해 누적하고, 공적조서·근무성적평가서·CV 초안을 AI로 생성·다운로드할 수 있게 하는 Streamlit 웹앱**입니다. (교육 목적 프로젝트)

---

## 2. 사용자·역할

- **일반 과원(데모 사용자)**: `pages/my_page.py` 대시보드, 이력 입력, 문서 생성기 사용.
- **인사담당자(`hr_admin`)**: 네비게이션에 **관리자 페이지**가 추가됨. 대시보드(`my_page`)에서는 “관리자 페이지를 쓰라”는 안내 후 일반 위젯은 제한적.
- 데모는 **프로필 헤더에서 사용자 전환**이 가능합니다 (`components/profile_header.py`).

---

## 3. 앱 진입·네비게이션

- **진입점**: `app.py` — `st.set_page_config`, `st.navigation`으로 멀티 페이지 구성.
- **페이지 목록** (순서대로):
  1. `pages/my_page.py` — **내 정보** (홈/대시보드)
  2. `pages/1_입력_어시스턴트.py` — **이력 입력 어시스턴트**
  3. `pages/2_문서_생성기.py` — **맞춤형 이력 문서 생성기**
  4. `pages/3_관리자_페이지.py` — **관리자 페이지** (`current_employee_id == "hr_admin"` 일 때만 추가)

---

## 4. 핵심 기능 (페이지별)

| 페이지 | 파일 | 하는 일 |
|--------|------|---------|
| 내 정보 | `pages/my_page.py` | 경력 타임라인, AI 강점 분석(Plotly 레이더), 추천 커리어 패스, 챗봇 패널. 입력 어시스턴트와 동기화 토큰(`profile_data_sync_token`)으로 새로고침 연동. |
| 이력 입력 어시스턴트 | `pages/1_입력_어시스턴트.py` | 업무/성과 구조화 입력, **GPT 문장 보조**(초안·성과 중심·공적조서 문체·평가 요약 등), 자동수집 후보 UI. |
| 문서 생성기 | `pages/2_문서_생성기.py` | 공적조서 / 근무성적평가서 / CV 한·영 **양식 데이터를 GPT로 생성** → 미리보기 → **python-docx로 DOCX 빌드·다운로드**. |
| 관리자 | `pages/3_관리자_페이지.py` | 실·국·과 필터, 과원 테이블, 검색·정렬, **CSV/엑셀 다운로드**. |

---

## 5. 기술 스택·외부 의존

- **UI**: Streamlit  
- **DB**: Supabase(Postgres) — **`USE_SUPABASE=false`면 mock** (`utils/mock_loader.py` 등)  
- **AI**: OpenAI API (기본 모델은 `.env.example`의 `OPENAI_MODEL=gpt-4o-mini`)  
- **문서**: `python-docx` (템플릿/빌더: `services/docx_template_service.py`)  
- **차트**: Plotly  
- **선택**: Naver News API, Perplexity API (뉴스·보강 등 스크립트/기능에 사용 가능)

---

## 6. 아키텍처(개념)

```
Streamlit Pages → components/ → services/ → Supabase 또는 Mock
                                      ↕
                               OpenAI API
```

- 서비스 계층이 **Supabase와 mock을 추상화**; 연결 실패 시 mock으로 **fallback**하는 패턴이 readme에 명시됨.
- **API 키 없을 때** AI 관련 기능은 **fallback 응답**을 제공하는 설계(문서·챗봇·문장 보조).

---

## 7. 주요 코드 위치 (빠른 참조)

| 영역 | 경로 |
|------|------|
| 챗봇 | `components/assistant_panel.py`, `services/assistant_service.py` |
| 문서 GPT 생성 | `services/document_ai_service.py` |
| DOCX 생성 | `services/docx_template_service.py` |
| 직원·경력 CRUD | `services/employee_service.py` |
| 강점 분석 | `services/analysis_service.py` |
| 추천 | `services/recommendation_service.py` |
| 자동수집 후보 | `services/candidate_service.py`, `components/candidate_items.py` |
| 관리자 조직·과원 | `services/admin_service.py` |

---

## 8. 환경 변수 (이름만 — 실제 값은 공유하지 말 것)

`.env.example` 기준:

- `OPENAI_API_KEY` — **문서·챗봇·문장 보조에 사용 (핵심)**  
- `OPENAI_MODEL` — 예: `gpt-4o-mini`  
- `SUPABASE_URL`, `SUPABASE_ANON_KEY` — Supabase 사용 시  
- `USE_SUPABASE` — `true` / `false` (기본 mock: `false`)  
- `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET` — 선택  
- `PERPLEXITY_API_KEY` — 선택  

---

## 9. 실행·테스트

```bash
streamlit run app.py
# http://localhost:8501

python -m pytest tests/ -v
```

- Python **3.11+** 권장 (`readme.md`).

---

## 10. GPT에게 물을 때 유용한 맥락

- “공무원 HR 도구”이지만 **데모/mock이 기본**이라 로컬에서 바로 UI 흐름 확인 가능.  
- **문서 종류**: 공적조서, 근무성적평가서 초안, CV 한/영 — 모두 **초안 생성 + DOCX**가 목표.  
- **관리자 페이지**는 특정 계정(`hr_admin`)에서만 의미 있음.  
- 민감 정보는 **저장소·`.env`에만** 있고, 이 문서에는 **비밀을 넣지 않음**.

---

*원본 상세: 저장소 루트의 `readme.md`*
