# PaperAlchemy

AI 멀티 에이전트 기반 연구 아이디어 생성 시스템

## 개요

PaperAlchemy는 연구 주제를 입력하면 4개 LLM(Claude, Codex, Gemini, Ollama)이 협력하여 최신 논문을 분석하고 혁신적인 연구 아이디어를 생성하는 시스템입니다.

3개 학술 논문 데이터베이스(Semantic Scholar, arXiv, OpenAlex)를 통합 검색하여 가장 관련성 높은 논문들을 수집하고, AI 기반 평가를 통해 독창성, 실현가능성, 영향력, 시의성을 종합적으로 평가한 후 자동으로 연구 계획서 초안을 생성합니다.

## 특징

- **4개 LLM 앙상블 아이디어 생성**: Claude, Codex, Gemini, Ollama의 다양한 사고방식을 활용하여 창의적이고 실현 가능한 아이디어 도출
- **3개 논문 DB 통합 검색**: Semantic Scholar, arXiv, OpenAlex에서 동시에 검색하여 중복 제거 후 관련성 순으로 정렬
- **AI 기반 참신성 평가**: 독창성, 실현가능성, 영향력, 시의성 4가지 기준으로 각 아이디어를 종합 평가
- **자동 연구 계획서 생성**: 최고 점수 아이디어를 바탕으로 배경, 목표, 방법, 기대효과를 포함한 완성도 높은 연구 계획서 초안 자동 생성
- **완전 무료**: Claude Code 구독, Python, Ollama만 있으면 추가 비용 없음

## 필요 조건

### 필수
- **Claude Code** (Claude Max 구독)
- **Python 3.11+**

### 선택
- **Ollama** (로컬 LLM 사용 원할 경우)

## 설치

### 1단계: 저장소 클론

```bash
git clone https://github.com/your-username/PaperAlchemy.git
cd PaperAlchemy
```

### 2단계: Python 의존성 설치

```bash
pip install -r tools/requirements.txt
```

### 3단계: 환경 설정

`.env.example`을 복사하여 `.env` 파일을 생성합니다:

```bash
cp .env.example .env
```

`.env` 파일을 편집하여 필요한 API 키를 설정합니다:

```env
# [필수] OpenAlex API 키 (무료, 2026-02-13부터 필수)
OPENALEX_API_KEY=your_api_key_here

# [선택] Semantic Scholar API 키 (무료, rate limit 확보용)
SEMANTIC_SCHOLAR_API_KEY=your_api_key_here

# [선택] Ollama 서버 주소 (기본값: http://localhost:11434)
OLLAMA_BASE_URL=http://localhost:11434

# [선택] Ollama 모델 이름 (기본값: llama3.2)
OLLAMA_MODEL=llama3.2
```

### 4단계: (선택) Ollama 설치 및 모델 다운로드

Ollama를 사용하려면 먼저 [Ollama 공식 사이트](https://ollama.ai)에서 설치합니다.

그 후 모델을 다운로드합니다:

```bash
ollama pull llama3.2
```

## 사용법

### 방법 1: 이 저장소에서 직접 실행 (기본)

PaperAlchemy 디렉토리에서 Claude Code를 열고 슬래시 커맨드를 실행합니다:

```bash
cd PaperAlchemy
claude  # Claude Code 실행
```

```
/research-idea "attention mechanisms in NLP"
```

### 방법 2: 다른 프로젝트에서 사용 (프로젝트 커맨드)

기존 프로젝트에 PaperAlchemy 슬래시 커맨드를 추가할 수 있습니다:

```bash
# 1. PaperAlchemy 클론 (아직 하지 않았다면)
git clone https://github.com/varde80/PaperAlchemy.git ~/PaperAlchemy

# 2. 대상 프로젝트에 .claude/commands 디렉토리 생성
mkdir -p /path/to/your-project/.claude/commands

# 3. 슬래시 커맨드 파일 심볼릭 링크
ln -s ~/PaperAlchemy/.claude/commands/research-idea.md \
      /path/to/your-project/.claude/commands/research-idea.md

# 4. 대상 프로젝트에서 tools/, prompts/ 심볼릭 링크
ln -s ~/PaperAlchemy/tools /path/to/your-project/tools
ln -s ~/PaperAlchemy/prompts /path/to/your-project/prompts
```

이제 대상 프로젝트에서 `/research-idea "주제"` 를 사용할 수 있습니다.

### 방법 3: 모든 프로젝트에서 사용 (글로벌 커맨드)

Claude Code는 `~/.claude/commands/` 에 위치한 커맨드를 모든 프로젝트에서 사용할 수 있습니다:

```bash
# 1. PaperAlchemy 클론 (아직 하지 않았다면)
git clone https://github.com/varde80/PaperAlchemy.git ~/PaperAlchemy

# 2. 글로벌 커맨드 디렉토리에 심볼릭 링크
mkdir -p ~/.claude/commands
ln -s ~/PaperAlchemy/.claude/commands/research-idea.md \
      ~/.claude/commands/research-idea.md

# 3. Python 의존성 설치 (글로벌)
pip install -r ~/PaperAlchemy/tools/requirements.txt

# 4. 환경 변수 설정
cp ~/PaperAlchemy/.env.example ~/PaperAlchemy/.env
# .env 파일 편집하여 API 키 입력
```

> **참고**: 글로벌 커맨드로 등록하면 어느 디렉토리에서든 `/research-idea "주제"` 를 실행할 수 있습니다.
> 단, `tools/`와 `prompts/` 경로가 PaperAlchemy 설치 위치를 기준으로 참조되므로,
> 슬래시 커맨드 파일 내 경로가 절대 경로인지 확인하거나 PaperAlchemy 디렉토리에서 실행하세요.

### 실행 예시

```
/research-idea "attention mechanisms in NLP"
```

또는

```
/research-idea "graph neural networks for drug discovery"
```

### 출력

시스템은 다음 파일들이 포함된 세션 디렉토리를 생성합니다:

```
output/20260209_120000_attention/
├── papers.json              # 수집된 논문 데이터
├── analysis.json            # 트렌드 및 갭 분석 결과
├── raw_ideas.json           # 4개 LLM이 생성한 원본 아이디어
├── evaluated_ideas.json     # 참신성 평가가 적용된 아이디어
├── proposal.md              # 최종 연구 계획서
└── summary.md               # 실행 요약 보고서
```

## 파이프라인 아키텍처

PaperAlchemy는 5단계 파이프라인으로 구성됩니다:

### Step 1: 논문 검색
- Semantic Scholar, arXiv, OpenAlex에서 동시에 관련 논문 검색
- 중복 제거 및 관련성 점수 계산
- 최대 30개의 가장 관련성 높은 논문 선별

### Step 2: 연구 분석
- Claude가 논문 컬렉션 분석
- 현재 활발한 연구 트렌드(3-5개) 식별
- 미충족된 연구 갭(3-5개) 도출
- 각 트렌드에 대한 모멘텀 지표 계산

### Step 3: 아이디어 생성 (병렬 4-LLM)
- **Claude**: 체계적이고 논리적인 아이디어 생성
- **Codex**: 구현 관점에서의 기술적 혁신
- **Gemini**: 다양한 분야 간 통합적 관점
- **Ollama**: 오픈소스 LLM 기반 대안적 아이디어
- 4개 LLM의 결과를 병합하여 중복 제거

### Step 4: 참신성 평가
- Gemini가 모든 아이디어를 평가
- 각 아이디어에 4가지 점수 부여:
  - **독창성(Originality)**: 기존 연구와의 차별점
  - **실현가능성(Feasibility)**: 리소스와 기술로 달성 가능성
  - **영향력(Impact)**: 학계/산업에 미칠 긍정적 영향
  - **시의성(Timeliness)**: 현재 연구 커뮤니티 수요 정도
- 4개 점수를 종합한 최종 점수(0-10) 계산

### Step 5: 연구 계획서 작성
- 최고 점수를 받은 아이디어 선택
- Claude가 완전한 연구 계획서 작성:
  - 연구 제목
  - 연구 배경 및 동기
  - 구체적 연구 목표
  - 제안 방법론
  - 예상 결과 및 기대효과
  - 일정 및 자원 계획

## 프로젝트 구조

```
PaperAlchemy/
├── README.md                     # 이 파일
├── .env.example                  # 환경 변수 템플릿
├── .gitignore
├── tools/                        # Python 유틸리티 스크립트
│   ├── search_papers.py         # 3개 DB에서 논문 검색
│   ├── extract_json.py          # MCP 출력에서 JSON 추출
│   ├── merge_ideas.py           # 4개 LLM 아이디어 병합 및 중복 제거
│   ├── ollama_generate.py       # Ollama API 호출
│   ├── format_output.py         # 최종 보고서 생성
│   └── requirements.txt         # Python 의존성
├── prompts/                      # LLM 프롬프트 템플릿
│   ├── analysis.md              # 트렌드/갭 분석 지시사항
│   ├── idea_claude.md           # Claude용 아이디어 생성 프롬프트
│   ├── idea_codex.md            # Codex용 아이디어 생성 프롬프트
│   ├── idea_gemini.md           # Gemini용 아이디어 생성 프롬프트
│   ├── idea_ollama.md           # Ollama용 아이디어 생성 프롬프트
│   ├── novelty_eval.md          # 참신성 평가 지시사항
│   └── proposal.md              # 연구 계획서 작성 지시사항
├── .claude/
│   └── commands/
│       └── research-idea.md     # Claude Code 커맨드 정의
├── tests/                        # 테스트 파일
└── output/                       # 실행 결과 저장 (git 무시)
```

## LLM 역할 설명

각 LLM은 고유한 강점으로 다양한 관점의 아이디어를 제공합니다:

| LLM | 강점 | 아이디어 특성 |
|-----|------|------------|
| **Claude** | 논리적 추론, 체계적 사고 | 기존 방법의 체계적 확장, 방법론 융합 |
| **Codex** | 코드 생성, 구현 중심 | 기술적 혁신, 프로토콜 설계 |
| **Gemini** | 대규모 컨텍스트, 다학제 통합 | 분야 간 교차 융합, 창의적 조합 |
| **Ollama** | 오픈소스, 다양한 모델 지원 | 산업 친화적, 재현 가능한 아이디어 |

## 비용

**모든 비용이 0입니다.** 다음과 같은 이유로 추가 구독료가 필요하지 않습니다:

- **Claude**: Claude Max 구독에 포함된 Claude API 사용
- **Codex**: 기존 OpenAI 구독 활용 (또는 무료 API 티어)
- **Gemini**: Google의 무료 API 티어 활용
- **Ollama**: 완전 오픈소스, 로컬 실행
- **논문 DB**:
  - Semantic Scholar: 무료 API
  - arXiv: 무료 API
  - OpenAlex: 무료 API (API 키 필수)

## 자주 묻는 질문 (FAQ)

### Q1: OpenAlex API 키를 어떻게 발급받나요?

https://openalex.org/api-key 에서 이메일 주소만으로 무료 발급 가능합니다. 2026-02-13부터는 필수입니다.

### Q2: Ollama 없이도 사용 가능한가요?

네, 가능합니다. Ollama는 선택사항입니다. Ollama를 설치하지 않으면 Claude, Codex, Gemini 3개 LLM의 아이디어만 생성됩니다.

### Q3: Rate limit에 걸리면 어떻게 하나요?

- Semantic Scholar: API 키 설정으로 전용 rate limit 확보
- arXiv: 요청 간 3초 대기로 자동 처리
- OpenAlex: 요청 간 자동 대기로 처리

필요시 `.env`에서 대기 시간을 조정할 수 있습니다.

### Q4: 생성된 아이디어의 품질이 좋지 않으면?

다음을 시도해보세요:

1. 더 구체적인 연구 주제 입력 (예: "Graph Neural Networks"보다 "Graph Neural Networks for Protein Structure Prediction")
2. 아이디어 생성 후 상위 5개까지 검토 (최고 점수만 계획서로 변환됨)
3. 프롬프트 파일(`prompts/`) 수정하여 평가 기준 조정

### Q5: 결과를 수정하거나 재생성할 수 있나요?

네, 각 단계의 JSON 파일을 수정하면 이후 단계부터 다시 실행할 수 있습니다. 예를 들어 `evaluated_ideas.json`을 수정한 후 Step 5만 다시 실행하면 새로운 계획서를 생성합니다.

### Q6: 어떤 논문 형식이 지원되나요?

- 저널 논문 (Semantic Scholar, OpenAlex)
- arXiv 프리프린트
- 학위 논문
- 학회 논문 (Proceedings)

모든 형식의 메타데이터(제목, 저자, 초록, 인용 수, 발행연도)를 수집합니다.

## 라이센스

MIT License - 상세는 LICENSE 파일을 참고하세요.

## 기여

버그 보고, 기능 제안, 프롬프트 개선 등의 기여를 환영합니다. Pull Request를 통해 기여할 수 있습니다.

## 피드백 및 지원

문제 발생 시 GitHub Issues에서 보고해주세요. 다음 정보를 포함하면 빠른 해결에 도움이 됩니다:

- 사용한 연구 주제
- 에러 메시지 전체
- `.env` 설정 상태 (민감한 정보는 제외)
- Python 버전

---

**PaperAlchemy**를 통해 혁신적인 연구 아이디어를 발견하세요!
