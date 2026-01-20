# ADFGVX Cipher Generator

Unity 미니게임용 ADFGVX 암호화/복호화 자동 생성 도구

## 개요

ADFGVX 암호는 1차 세계대전 당시 독일군이 사용한 암호 방식으로, 치환(Substitution)과 전치(Transposition) 두 단계로 구성됩니다.

이 도구는 AI 에이전트가 호출하여 불완전한 JSON 파일의 빈 필드를 자동으로 채워주는 스크립트입니다.

## 요구사항

- Python 3.x (표준 라이브러리만 사용, 별도 패키지 설치 불필요)

## 사용법

### 1. 환경 설정

`.env.example`을 `.env`로 복사하여 설정:

```bash
cp .env.example .env
```

`.env` 파일 내용:
```
ADFGVX_INPUT_FILE=input.json
ADFGVX_OUTPUT_DIR=output
ADFGVX_OUTPUT_SUFFIX=_complete
```

### 2. 실행

```bash
# .env 설정 사용 (인자 없이)
python adfgvx_generator.py

# 커맨드라인 인자 사용 (환경변수보다 우선)
python adfgvx_generator.py input.json
python adfgvx_generator.py input.json output.json
```

## 입력 JSON 형식

```json
{
    "Encrypt": {
        "스테이지ID": {
            "targetText": "평문",
            "encryptTable": "테이블번호(0~6)",
            "encryptKey": "전치키"
        }
    },
    "Decrypt": {
        "스테이지ID": {
            "title": "제목(선택)",
            "targetText": "ADFGVX암호문",
            "decryptTable": "테이블번호(0~6)",
            "decryptKey": "전치키"
        }
    }
}
```

### 필수 입력 필드

| 섹션 | 필드 | 설명 |
|------|------|------|
| Encrypt | `targetText` | 암호화할 평문 |
| Encrypt | `encryptTable` | 치환 테이블 번호 (0~6) |
| Encrypt | `encryptKey` | 전치키 |
| Decrypt | `targetText` | 복호화할 ADFGVX 암호문 |
| Decrypt | `decryptTable` | 치환 테이블 번호 (0~6) |
| Decrypt | `decryptKey` | 전치키 |

### 자동 생성 필드

| 섹션 | 필드 | 설명 |
|------|------|------|
| Encrypt | `encryptTransposeText` | 치환 결과 (전치 전) |
| Encrypt | `resultText` | 최종 암호문 |
| Decrypt | `decryptTransposeText` | 전치 복원 결과 |
| Decrypt | `resultText` | 복호화된 평문 |

## 유효성 검사

스크립트는 다음 조건을 검사합니다:

- **Encrypt**: `평문길이 × 2`가 `전치키 길이`로 나누어떨어져야 함
- **Decrypt**: `암호문 길이`가 `전치키 길이`로 나누어떨어져야 함
- **Decrypt**: `암호문 길이`가 2로 나누어떨어져야 함
- **Decrypt**: 암호문이 A, D, F, G, V, X 문자로만 구성되어야 함
- 테이블 번호는 0~6 범위

## 치환 테이블

`Tables/` 폴더에 7개의 테이블 파일이 있습니다 (Table_0.txt ~ Table_6.txt).

각 테이블은 36자로 구성된 6×6 치환표입니다:

```
     A  D  F  G  V  X
  ┌──────────────────
A │  1  2  3  4  5  6
D │  7  8  9 10 11 12
F │ 13 14 15 16 17 18
G │ 19 20 21 22 23 24
V │ 25 26 27 28 29 30
X │ 31 32 33 34 35 36
```

## 예시

### 입력 (input.json)
```json
{
    "Encrypt": {
        "5": {
            "targetText": "SCREEN-DEPLOYED",
            "encryptTable": "0",
            "encryptKey": "HUGIN"
        }
    },
    "Decrypt": {
        "6": {
            "title": "NEW-ERA",
            "targetText": "AXGXFXGXFGGGAAFAVGVADGDADXAAFX",
            "decryptTable": "1",
            "decryptKey": "MUNIN"
        }
    }
}
```

### 출력 (input_complete.json)
```json
{
    "Encrypt": {
        "5": {
            "targetText": "SCREEN-DEPLOYED",
            "encryptTable": "0",
            "encryptKey": "HUGIN",
            "encryptTransposeText": "DDXDAGAFAFXVFGDFAFVVFFVGAXAFDF",
            "resultText": "XFFFVFDGXFFXDAGVGDAFDVAFDAVAFA"
        }
    },
    "Decrypt": {
        "6": {
            "title": "NEW-ERA",
            "targetText": "AXGXFXGXFGGGAAFAVGVADGDADXAAFX",
            "decryptTable": "1",
            "decryptKey": "MUNIN",
            "decryptTransposeText": "GDAAVXXAXAFAFGDGAAXGGFVFDGXGXA",
            "resultText": "SCREEN-ACTIVATE"
        }
    }
}
```

## 파일 구조

```
ADFGVX/
├── adfgvx_generator.py    # 메인 스크립트
├── .env                   # 환경 설정
├── .env.example           # 환경 설정 예시
├── Tables/                # 치환 테이블
│   ├── Table_0.txt
│   ├── Table_1.txt
│   └── ...
└── output/                # 출력 폴더 (자동 생성)
```
