# Mindly

Mindly e um diario de voz com IA emocional. O usuario grava um audio no navegador, o frontend envia para o backend principal em Java, o Java encaminha para o microservico de IA em Python, e a resposta volta para a interface com transcricao, emocao/sentimento e score de confianca.

## Arquitetura

```text
Mindly/
  frontend/      Angular 18 standalone + Angular Material
  backend-java/  Spring Boot + Maven, backend principal/orquestrador
  backend-ai/    FastAPI, microservico de voz/IA preparado para SenseVoice
```

Fluxo do audio:

1. Angular grava o audio usando `MediaRecorder`.
2. Angular envia `multipart/form-data` para `backend-java`.
3. Spring Boot valida a requisicao, encaminha o arquivo para `backend-ai` e salva o resultado em memoria.
4. FastAPI salva o audio temporariamente e chama o provider de fala configurado.
5. O provider retorna transcricao, emocao/sentimento e confianca.
6. Spring Boot devolve o resultado ao Angular.
7. Angular exibe o resultado e atualiza o historico temporario.

## Tecnologias

- Frontend: Angular 18 standalone, Angular Material, RxJS, TypeScript
- Backend principal: Java 17+, Spring Boot, Maven, WebClient
- IA de voz: Python 3.11+, FastAPI, Uvicorn, Pydantic, FunASR, SenseVoice
- Sem Docker, banco de dados ou autenticacao neste primeiro momento

## Executando localmente

### 1. Backend AI

```bash
cd backend-ai
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Use Python 3.11 ou 3.12 para o `backend-ai`. No Windows com Python 3.13, a dependencia `editdistance` usada pelo FunASR pode nao ter wheel binario e tentar compilar C++, exigindo Microsoft C++ Build Tools. Se quiser manter Python 3.13, instale o compilador C++ antes de `pip install -r requirements.txt`.

O provider padrao e `sensevoice`, usando `iic/SenseVoiceSmall` via FunASR. Na primeira execucao, o modelo sera baixado pelo backend de modelos usado pelo FunASR.

O audio gravado pelo navegador chega em `webm/opus`. O backend-ai converte o arquivo para `wav` mono 16 kHz antes da inferencia. Instale o `ffmpeg` no Windows e deixe o executavel no `PATH`, ou configure `FFMPEG_PATH` em um arquivo `.env`. Se o PATH do Windows estiver quebrado, o projeto tambem tenta usar o binario fornecido por `imageio-ffmpeg`.

Exemplo de `.env` opcional:

```bash
SPEECH_PROVIDER=sensevoice
SENSEVOICE_MODEL=iic/SenseVoiceSmall
SENSEVOICE_DEVICE=cpu
SENSEVOICE_LANGUAGE=auto
SENSEVOICE_USE_VAD=false
FFMPEG_PATH=ffmpeg
```

Para fallback/testes sem IA real:

```bash
set SPEECH_PROVIDER=mock
```

### 2. Backend Java

```bash
cd backend-java
mvn spring-boot:run
```

O Spring Boot sobe em `http://localhost:8080` e chama o FastAPI em `http://127.0.0.1:8001`.

### 3. Frontend

```bash
cd frontend
npm install
npm start
```

O Angular sobe em `http://localhost:4200`.

## Endpoints

### Spring Boot

Processar diario de voz:

```http
POST http://localhost:8080/api/voice-diary
Content-Type: multipart/form-data

file=<audio>
```

Listar historico temporario:

```http
GET http://localhost:8080/api/voice-diary/history
```

### FastAPI

Analisar audio:

```http
POST http://localhost:8001/analyze-audio
Content-Type: multipart/form-data

file=<audio>
```

Resposta esperada:

```json
{
  "transcription": "Texto transcrito pelo SenseVoice.",
  "emotion": "happy",
  "sentiment": "positive",
  "confidence": 0.85,
  "provider": "sensevoice"
}
```

## Comunicacao entre servicos

O Angular nao conhece o microservico Python. Ele envia audio para o Spring Boot, que atua como backend principal e orquestrador. Essa decisao preserva uma fronteira clara para futuras regras de negocio, persistencia, autenticacao e auditoria.

O Spring Boot usa HTTP multipart para encaminhar o audio ao FastAPI. O FastAPI nao depende de uma engine especifica: o endpoint chama `SpeechAnalysisService`, que escolhe um `BaseSpeechProvider` via factory. Assim, Whisper, SenseVoice ou outro modelo podem ser adicionados sem alterar o endpoint.

## Provider SenseVoice

O `backend-ai` possui uma camada de strategy/provider:

- `BaseSpeechProvider`: contrato comum para qualquer engine de fala.
- `SenseVoiceProvider`: provider real com FunASR e `iic/SenseVoiceSmall`.
- `MockSpeechProvider`: fallback local para testes.
- `WhisperProvider`: placeholder para integracao futura com Whisper.
- `SpeechProviderFactory`: escolhe o provider por configuracao.

O trabalho principal do SenseVoice fica em `backend-ai/app/services/providers/sensevoice_provider.py`. Ele:

- converte `webm/opus` para `wav` usando `ffmpeg`;
- carrega o modelo uma vez por processo;
- usa `language="auto"` para deteccao automatica quando possivel;
- extrai o token emocional retornado pelo SenseVoice;
- mapeia a emocao para sentimento (`positive`, `neutral`, `negative`);
- registra logs detalhados de conversao, carregamento, inferencia e falhas.
