# 연구 아이디어 생성 파이프라인

연구 주제: $ARGUMENTS

이 파이프라인은 5단계로 구성됩니다. 각 단계를 순서대로 실행하고, 진행 상황을 보고하세요.

---

## 준비 단계

1. **세션 디렉토리 생성**: Bash 도구로 세션 디렉토리를 만드세요.
   - 현재 시각 기반 디렉토리명: `output/{YYYYMMDD_HHMMSS}_{topic_slug}/`
   - `topic_slug`는 주제(`$ARGUMENTS`)의 처음 3단어를 lowercase로 변환하고 underscore로 연결한 것입니다.
   - 예: "Graph Neural Networks for Drug Discovery" → `graph_neural_networks`
   - Bash로 `date +%Y%m%d_%H%M%S`를 사용해 타임스탬프를 생성하고, `mkdir -p`로 디렉토리를 생성하세요.
   - 이후 모든 단계에서 이 세션 디렉토리 경로를 `{session}`으로 참조합니다.

2. **Python 의존성 확인**: Bash 도구로 `pip install -r tools/requirements.txt`를 실행하세요. 이미 설치되어 있으면 빠르게 넘어갑니다.

---

## Step 1: 논문 검색

Bash 도구로 다음 명령을 실행하세요:

```
python tools/search_papers.py "$ARGUMENTS" --max-papers 30 --output output/{session}/papers.json --verbose
```

실행 후 결과를 확인하세요:
- `papers.json`이 비어있거나 논문이 0건이면 경고 메시지를 출력하되 파이프라인을 계속 진행합니다.
- 수집된 논문 수를 확인하세요.

진행 보고: **"[1/5] 논문 검색 완료: {N}개 논문 수집"**

---

## Step 2: 연구 분석

이 단계는 Claude가 직접 수행합니다. Task 서브에이전트를 사용하지 마세요.

1. Read 도구로 `prompts/analysis.md` 파일을 읽으세요.
2. Read 도구로 `output/{session}/papers.json` 파일을 읽으세요.
3. `analysis.md`의 지시사항에 따라 `papers.json`의 논문 데이터를 분석하세요.
4. 분석 결과를 JSON 형식으로 구성하여 Write 도구로 `output/{session}/analysis.json`에 저장하세요.
5. 분석에서 식별된 트렌드 수와 갭 수를 파악하세요.

진행 보고: **"[2/5] 연구 분석 완료: {N}개 트렌드, {N}개 갭 식별"**

---

## Step 3: 아이디어 생성 (4개 LLM 병렬)

**중요: 아래 3A, 3B, 3C, 3D를 단일 응답에서 동시에 호출하여 진정한 병렬 실행을 달성하세요. 순차 실행하지 마세요.**

### 3A: Claude Task 서브에이전트

Task 도구를 사용하세요:
- `subagent_type`: `"general-purpose"`
- `prompt`: Read 도구로 `prompts/idea_claude.md`를 미리 읽은 내용과 `output/{session}/analysis.json`의 내용을 결합하여 전달하세요. 프롬프트 마지막에 "결과를 JSON 배열로 출력하세요"를 추가하세요.

Task 결과를 Write 도구로 `output/{session}/claude_ideas.json`에 저장하세요.

### 3B: Codex CLI (background)

먼저 Bash 도구로 임시 프롬프트 파일을 생성하세요:
```bash
cat prompts/idea_codex.md > /tmp/paperalchemy_codex_prompt.md
echo "\n\n--- 컨텍스트 ---\n" >> /tmp/paperalchemy_codex_prompt.md
cat output/{session}/analysis.json >> /tmp/paperalchemy_codex_prompt.md
```

그런 다음 `ask_codex` MCP 도구를 호출하세요:
- `agent_role`: `"analyst"`
- `prompt_file`: `/tmp/paperalchemy_codex_prompt.md`
- `output_file`: `output/{session}/codex_raw_output.txt`
- `background`: `true`

### 3C: Gemini CLI (background)

먼저 Bash 도구로 임시 프롬프트 파일을 생성하세요:
```bash
cat prompts/idea_gemini.md > /tmp/paperalchemy_gemini_prompt.md
echo "\n\n--- 논문 데이터 ---\n" >> /tmp/paperalchemy_gemini_prompt.md
cat output/{session}/papers.json >> /tmp/paperalchemy_gemini_prompt.md
echo "\n\n--- 분석 결과 ---\n" >> /tmp/paperalchemy_gemini_prompt.md
cat output/{session}/analysis.json >> /tmp/paperalchemy_gemini_prompt.md
```

그런 다음 `ask_gemini` MCP 도구를 호출하세요:
- `agent_role`: **반드시 `"writer"`** (analyst나 designer가 아님!)
- `prompt_file`: `/tmp/paperalchemy_gemini_prompt.md`
- `output_file`: `output/{session}/gemini_raw_output.txt`
- `background`: `true`

### 3D: Ollama (background)

Bash 도구를 `run_in_background: true`로 실행하세요:
```bash
python tools/ollama_generate.py --prompt-file prompts/idea_ollama.md --context-file output/{session}/analysis.json --output output/{session}/ollama_ideas.json
```

### 3E: 결과 수집 및 후처리

4개 작업 모두 완료될 때까지 대기하세요:
- Codex: `check_job_status` 또는 `wait_for_job`으로 완료 확인
- Gemini: `check_job_status` 또는 `wait_for_job`으로 완료 확인
- Ollama: Bash 백그라운드 작업 완료 확인
- Claude Task: 동기 실행이므로 이미 완료

**MCP 출력 후처리** - Bash 도구로 실행하세요:
```bash
python tools/extract_json.py --input output/{session}/codex_raw_output.txt --output output/{session}/codex_ideas.json --schema ideas
```
```bash
python tools/extract_json.py --input output/{session}/gemini_raw_output.txt --output output/{session}/gemini_ideas.json --schema ideas
```

**아이디어 병합** - Bash 도구로 실행하세요:
```bash
python tools/merge_ideas.py \
  --claude output/{session}/claude_ideas.json \
  --codex output/{session}/codex_ideas.json \
  --gemini output/{session}/gemini_ideas.json \
  --ollama output/{session}/ollama_ideas.json \
  --output output/{session}/raw_ideas.json
```

진행 보고: **"[3/5] 아이디어 생성 완료: {N}개 아이디어 (Claude: {n}, Codex: {n}, Gemini: {n}, Ollama: {n})"**

---

## Step 4: 참신성 평가

먼저 Bash 도구로 임시 프롬프트 파일을 생성하세요:
```bash
cat prompts/novelty_eval.md > /tmp/paperalchemy_eval_prompt.md
echo "\n\n--- 논문 데이터 ---\n" >> /tmp/paperalchemy_eval_prompt.md
cat output/{session}/papers.json >> /tmp/paperalchemy_eval_prompt.md
echo "\n\n--- 아이디어 목록 ---\n" >> /tmp/paperalchemy_eval_prompt.md
cat output/{session}/raw_ideas.json >> /tmp/paperalchemy_eval_prompt.md
```

그런 다음 `ask_gemini` MCP 도구를 호출하세요:
- `agent_role`: **반드시 `"writer"`** (analyst나 designer가 아님!)
- `prompt_file`: `/tmp/paperalchemy_eval_prompt.md`
- `output_file`: `output/{session}/eval_raw_output.txt`

완료 후 Bash 도구로 후처리하세요:
```bash
python tools/extract_json.py --input output/{session}/eval_raw_output.txt --output output/{session}/evaluated_ideas.json --schema evaluation
```

진행 보고: **"[4/5] 참신성 평가 완료: 최고 점수 {score}/10"**

---

## Step 5: 연구 계획서 작성

이 단계는 Claude가 직접 수행합니다. Task 서브에이전트를 사용하지 마세요.

1. Read 도구로 다음 파일들을 읽으세요:
   - `prompts/proposal.md`
   - `output/{session}/evaluated_ideas.json`
   - `output/{session}/analysis.json`
2. `proposal.md`의 지시사항에 따라 상위 3개 아이디어를 기반으로 연구 계획서를 작성하세요.
3. Write 도구로 `output/{session}/proposal.md`에 계획서를 저장하세요.

진행 보고: **"[5/5] 연구 계획서 작성 완료"**

---

## 마무리

Bash 도구로 최종 포맷팅을 실행하세요:
```bash
python tools/format_output.py --session-dir output/{session}/
```

최종 결과를 사용자에게 보고하세요:
- 수집된 논문 수
- 생성된 총 아이디어 수
- 상위 3개 아이디어의 제목과 참신성 점수
- 결과 디렉토리 전체 경로

---

## 폴백 로직

파이프라인 실행 중 다음 오류가 발생하면 대응 전략을 적용하세요:

- **`ask_codex` 실패 시**: Claude Task 서브에이전트가 `prompts/idea_codex.md`의 프롬프트를 사용하여 아이디어 생성을 대행합니다. 결과를 `output/{session}/codex_ideas.json`에 저장하세요.
- **`ask_gemini` 실패 시**: Claude Task 서브에이전트가 `prompts/idea_gemini.md`의 프롬프트를 사용하여 아이디어 생성을 대행합니다. 결과를 `output/{session}/gemini_ideas.json`에 저장하세요.
- **Ollama 미실행 또는 실패 시**: 해당 단계를 건너뛰고 나머지 3개 LLM 결과로 계속 진행합니다. `merge_ideas.py` 호출 시 `--ollama` 인자를 제외하세요.
- **논문 검색 0건 시**: 경고를 출력하고, 이후 단계에서 LLM 자체 지식을 기반으로 아이디어 생성을 시도합니다. analysis.json에 논문 데이터 대신 주제 키워드와 일반적인 연구 방향을 포함시키세요.
- **Step 4 Gemini 평가 실패 시**: Claude가 직접 `prompts/novelty_eval.md`의 지시에 따라 참신성 평가를 수행합니다.
