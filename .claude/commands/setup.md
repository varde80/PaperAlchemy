# PaperAlchemy 초기 설정

PaperAlchemy를 설정합니다. 아래 단계를 순서대로 실행하세요.

---

## Phase 1: 기본 환경 확인

1. **Python 버전 확인**: Bash로 `python3 --version`을 실행하세요.
   - 3.11 미만이면 사용자에게 Python 업그레이드를 안내하세요.

2. **Python 의존성 설치**: Bash로 `pip install -r tools/requirements.txt --quiet`를 실행하세요.

3. **`.env` 파일 확인**: `.env` 파일이 존재하는지 확인하세요.
   - 없으면 Bash로 `cp .env.example .env`를 실행하세요.
   - 이미 있으면 "기존 .env 파일을 유지합니다"라고 보고하세요.

진행 보고: **"[1/4] 기본 환경 확인 완료"**

---

## Phase 2: 논문 API 키 설정

사용자에게 API 키 설정을 안내하세요. AskUserQuestion 도구를 사용합니다.

### OpenAlex API 키

AskUserQuestion으로 다음을 물어보세요:
- 질문: "OpenAlex API 키를 입력해주세요. 무료 발급: https://openalex.org/api-key (2026-02-13부터 필수입니다)"
- 옵션:
  1. "나중에 설정" - 키 없이 진행
  2. "이미 .env에 설정됨" - 기존 설정 유지
  3. "직접 입력" - 사용자가 키를 입력

사용자가 키를 입력하면, Read 도구로 `.env`를 읽고 Edit 도구로 `OPENALEX_API_KEY=` 줄을 업데이트하세요.

### Semantic Scholar API 키

AskUserQuestion으로 다음을 물어보세요:
- 질문: "Semantic Scholar API 키를 설정하시겠습니까? (선택, 무료: https://www.semanticscholar.org/product/api#api-key-form)"
- 옵션:
  1. "건너뛰기" - 키 없이 진행 (기본 rate limit 사용)
  2. "이미 .env에 설정됨" - 기존 설정 유지
  3. "직접 입력" - 사용자가 키를 입력

진행 보고: **"[2/4] 논문 API 키 설정 완료"**

---

## Phase 3: LLM 프로바이더 감지

추가 LLM 서비스의 사용 가능 여부를 자동 감지합니다.

### Codex CLI 감지

Bash로 `which codex 2>/dev/null`을 실행하세요.
- 경로가 출력되면: Codex CLI 설치됨
- 빈 출력 또는 에러면: Codex CLI 미설치

### Gemini CLI 감지

Bash로 `which gemini 2>/dev/null`을 실행하세요.
- 경로가 출력되면: Gemini CLI 설치됨
- 빈 출력 또는 에러면: Gemini CLI 미설치

### Ollama 감지

Bash로 `curl -s --max-time 3 http://localhost:11434/api/tags 2>/dev/null`을 실행하세요.
- JSON 응답이 오면: Ollama 서버 실행 중
- 타임아웃 또는 에러면: Ollama 미실행

### 감지 결과 확인

감지 결과를 사용자에게 보고하고 AskUserQuestion으로 확인하세요:

질문: "다음 LLM 서비스가 감지되었습니다. 활성화할 항목을 선택하세요."
- 감지된 서비스는 옵션으로 표시 (예: "Codex CLI (감지됨) - 활성화")
- 감지되지 않은 서비스도 옵션으로 표시 (예: "Ollama (미감지) - 건너뛰기")
- multiSelect: true

진행 보고: **"[3/4] LLM 프로바이더 감지 완료"**

---

## Phase 4: 설정 저장 및 요약

### config.json 생성

감지 결과와 사용자 선택을 기반으로 `config.json`을 Write 도구로 저장하세요:

```json
{
  "llm_providers": {
    "claude": true,
    "codex": (감지 및 사용자 승인 시 true),
    "gemini": (감지 및 사용자 승인 시 true),
    "ollama": (감지 및 사용자 승인 시 true)
  },
  "paper_apis": {
    "semantic_scholar": true,
    "arxiv": true,
    "openalex": true
  },
  "ollama_model": "llama3.2",
  "max_papers": 30
}
```

### 설정 요약 출력

다음 형식으로 최종 요약을 출력하세요:

```
===================================
  PaperAlchemy 설정 완료!
===================================

LLM 프로바이더:
  Claude     : 활성 (필수)
  Codex CLI  : 활성/비활성
  Gemini CLI : 활성/비활성
  Ollama     : 활성/비활성

논문 API:
  Semantic Scholar : 활성 (API 키: 설정됨/미설정)
  arXiv           : 활성
  OpenAlex        : 활성 (API 키: 설정됨/미설정)

사용법:
  /research-idea "연구 주제"

예시:
  /research-idea "attention mechanisms in NLP"
  /research-idea "graph neural networks for drug discovery"

설정 변경:
  /setup 을 다시 실행하거나 config.json을 직접 수정하세요.
===================================
```

진행 보고: **"[4/4] 설정 완료!"**
