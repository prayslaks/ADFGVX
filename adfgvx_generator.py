"""
ADFGVX 암호화/복호화 자동 생성기
AI 에이전트가 호출하여 불완전한 JSON 파일을 완성시키는 스크립트

사용법:
    python adfgvx_generator.py [input.json] [output.json]

환경 변수 (.env 파일 지원):
    ADFGVX_INPUT_FILE: 입력 파일 경로 (커맨드라인 인자보다 우선순위 낮음)
    ADFGVX_OUTPUT_DIR: 출력 폴더 경로 (미지정시 입력 파일과 같은 폴더)
    ADFGVX_OUTPUT_SUFFIX: 출력 파일 접미사 (기본값: _complete)
"""

import json
import sys
import os
from typing import List, Dict, Any, Tuple

def get_base_dir() -> str:
    """실행 파일/스크립트의 기준 디렉토리 반환 (PyInstaller 호환)"""
    if getattr(sys, 'frozen', False):
        # PyInstaller로 빌드된 .exe 실행시
        return os.path.dirname(sys.executable)
    else:
        # 일반 Python 스크립트 실행시
        return os.path.dirname(os.path.abspath(__file__))

def load_env():
    """스크립트 디렉토리의 .env 파일 로드"""
    script_dir = get_base_dir()
    env_path = os.path.join(script_dir, ".env")

    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    if key not in os.environ:  # 기존 환경변수 우선
                        os.environ[key] = value

load_env()

# ADFGVX 문자 매핑
ADFGVX = ['A', 'D', 'F', 'G', 'V', 'X']
ADFGVX_DECODE = {'A': 0, 'D': 1, 'F': 2, 'G': 3, 'V': 4, 'X': 5}

def load_table(table_number: int) -> str:
    """치환 테이블 로드"""
    script_dir = get_base_dir()
    file_path = os.path.join(script_dir, "Tables", f"Table_{table_number}.txt")
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read().strip()

def get_key_priority(transpose_key: str) -> List[int]:
    """전치키 순위 결정 (1-based)"""
    key_priority = [1] * len(transpose_key)
    for i in range(len(transpose_key)):
        for j in range(len(transpose_key)):
            if i == j:
                continue
            if transpose_key[i] > transpose_key[j]:
                key_priority[i] += 1
            if transpose_key[i] == transpose_key[j] and i < j:
                key_priority[j] += 1
    return key_priority

def validate_encrypt_params(plaintext: str, transpose_key: str, table_number: int) -> Tuple[bool, str]:
    """암호화 파라미터 유효성 검사"""
    adfgvx_len = len(plaintext) * 2
    key_len = len(transpose_key)

    if adfgvx_len % key_len != 0:
        return False, f"평문 길이({len(plaintext)}) * 2 = {adfgvx_len}이 전치키 길이({key_len})로 나누어떨어지지 않습니다."

    if table_number < 0 or table_number > 6:
        return False, f"테이블 번호({table_number})가 유효하지 않습니다. (0~6)"

    return True, ""

def validate_decrypt_params(ciphertext: str, transpose_key: str, table_number: int) -> Tuple[bool, str]:
    """복호화 파라미터 유효성 검사"""
    cipher_len = len(ciphertext)
    key_len = len(transpose_key)

    if cipher_len % key_len != 0:
        return False, f"암호문 길이({cipher_len})가 전치키 길이({key_len})로 나누어떨어지지 않습니다."

    if cipher_len % 2 != 0:
        return False, f"암호문 길이({cipher_len})가 2로 나누어떨어지지 않습니다."

    valid_chars = set('ADFGVX')
    invalid_chars = set(ciphertext) - valid_chars
    if invalid_chars:
        return False, f"암호문에 유효하지 않은 문자가 포함되어 있습니다: {invalid_chars}"

    if table_number < 0 or table_number > 6:
        return False, f"테이블 번호({table_number})가 유효하지 않습니다. (0~6)"

    return True, ""

def encrypt(plaintext: str, transpose_key: str, table_number: int) -> Tuple[str, str]:
    """
    ADFGVX 암호화
    Returns: (encryptTransposeText, resultText)
    """
    substitution_table = load_table(table_number)
    key_priority = get_key_priority(transpose_key)
    key_len = len(transpose_key)

    # 1단계: 이중 문자 치환 (평문 -> ADFGVX 쌍)
    transpose_text = ""
    for char in plaintext:
        idx = substitution_table.find(char)
        if idx != -1:
            row = idx // 6
            col = idx % 6
            transpose_text += ADFGVX[row] + ADFGVX[col]

    # 2단계: 키 순위 전치
    ordered_text = [""] * key_len
    for i in range(key_len):
        for j in range(len(transpose_text) // key_len):
            ordered_text[key_priority[i] - 1] += transpose_text[i + key_len * j]

    result_text = "".join(ordered_text)

    return transpose_text, result_text

def decrypt(ciphertext: str, transpose_key: str, table_number: int) -> Tuple[str, str]:
    """
    ADFGVX 복호화
    Returns: (decryptTransposeText, resultText)
    """
    substitution_table = load_table(table_number)
    key_priority = get_key_priority(transpose_key)
    key_len = len(transpose_key)

    # 1단계: 키 순위 역전치
    chunk_size = len(ciphertext) // key_len
    ordered_text = [""] * key_len

    for i in range(key_len):
        start = (key_priority[i] - 1) * chunk_size
        for j in range(chunk_size):
            ordered_text[i] += ciphertext[start + j]

    # 열 순서대로 읽기
    transposed_text = ""
    for i in range(chunk_size):
        for j in range(key_len):
            transposed_text += ordered_text[j][i]

    # 2단계: 이중 문자 역치환 (ADFGVX 쌍 -> 평문)
    result_text = ""
    for i in range(0, len(transposed_text), 2):
        row = ADFGVX_DECODE[transposed_text[i]]
        col = ADFGVX_DECODE[transposed_text[i + 1]]
        result_text += substitution_table[col + row * 6]

    return transposed_text, result_text

def process_json(input_path: str, output_path: str) -> Dict[str, Any]:
    """
    불완전한 JSON 파일을 읽어서 완성된 JSON을 생성
    """
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    errors = []

    # Encrypt 섹션 처리
    if "Encrypt" in data:
        for stage_id, stage_data in data["Encrypt"].items():
            # 필수 필드 확인
            required = ["targetText", "encryptTable", "encryptKey"]
            missing = [f for f in required if f not in stage_data or not stage_data[f]]

            if missing:
                errors.append(f"Encrypt[{stage_id}]: 필수 필드 누락 - {missing}")
                continue

            target_text = stage_data["targetText"]
            table_number = int(stage_data["encryptTable"])
            key = stage_data["encryptKey"]

            # 유효성 검사
            valid, error_msg = validate_encrypt_params(target_text, key, table_number)
            if not valid:
                errors.append(f"Encrypt[{stage_id}]: {error_msg}")
                continue

            # 암호화 수행
            transpose_text, result_text = encrypt(target_text, key, table_number)
            stage_data["encryptTransposeText"] = transpose_text
            stage_data["resultText"] = result_text

    # Decrypt 섹션 처리
    if "Decrypt" in data:
        for stage_id, stage_data in data["Decrypt"].items():
            # 필수 필드 확인
            required = ["targetText", "decryptTable", "decryptKey"]
            missing = [f for f in required if f not in stage_data or not stage_data[f]]

            if missing:
                errors.append(f"Decrypt[{stage_id}]: 필수 필드 누락 - {missing}")
                continue

            target_text = stage_data["targetText"]
            table_number = int(stage_data["decryptTable"])
            key = stage_data["decryptKey"]

            # 유효성 검사
            valid, error_msg = validate_decrypt_params(target_text, key, table_number)
            if not valid:
                errors.append(f"Decrypt[{stage_id}]: {error_msg}")
                continue

            # 복호화 수행
            transpose_text, result_text = decrypt(target_text, key, table_number)
            stage_data["decryptTransposeText"] = transpose_text
            stage_data["resultText"] = result_text

    # 결과 출력
    if errors:
        print("=== 오류 발생 ===")
        for error in errors:
            print(f"  - {error}")
        print()

    # JSON 저장
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"완료: {output_path}")
    return {"success": len(errors) == 0, "errors": errors, "output_path": output_path}

def get_output_path(input_path: str, explicit_output: str = None) -> str:
    """출력 경로 결정 (우선순위: 명시적 지정 > 환경변수 > 기본값)"""
    if explicit_output:
        return explicit_output

    output_dir = os.environ.get("ADFGVX_OUTPUT_DIR", "")
    output_suffix = os.environ.get("ADFGVX_OUTPUT_SUFFIX", "_complete")

    input_filename = os.path.basename(input_path)
    base, ext = os.path.splitext(input_filename)
    output_filename = f"{base}{output_suffix}{ext}"

    if output_dir:
        # 출력 디렉토리가 지정된 경우
        if not os.path.isabs(output_dir):
            # 상대 경로면 스크립트 디렉토리 기준
            script_dir = get_base_dir()
            output_dir = os.path.join(script_dir, output_dir)
        os.makedirs(output_dir, exist_ok=True)
        return os.path.join(output_dir, output_filename)
    else:
        # 출력 디렉토리 미지정시 입력 파일과 같은 폴더
        input_dir = os.path.dirname(os.path.abspath(input_path))
        return os.path.join(input_dir, output_filename)

def get_input_path(explicit_input: str = None) -> str:
    """입력 경로 결정 (우선순위: 커맨드라인 > 환경변수)"""
    if explicit_input:
        return explicit_input

    env_input = os.environ.get("ADFGVX_INPUT_FILE", "")
    if env_input:
        if not os.path.isabs(env_input):
            script_dir = get_base_dir()
            env_input = os.path.join(script_dir, env_input)
        return env_input

    return None

def main():
    explicit_input = sys.argv[1] if len(sys.argv) >= 2 else None
    explicit_output = sys.argv[2] if len(sys.argv) >= 3 else None

    input_path = get_input_path(explicit_input)

    if not input_path:
        print("사용법: python adfgvx_generator.py [input.json] [output.json]")
        print("  input.json: 불완전한 JSON 파일 경로")
        print("  output.json: (선택) 완성된 JSON 파일 경로")
        print()
        print("환경 변수 (.env 파일 지원):")
        print("  ADFGVX_INPUT_FILE: 입력 파일 경로")
        print("  ADFGVX_OUTPUT_DIR: 출력 폴더 경로")
        print("  ADFGVX_OUTPUT_SUFFIX: 출력 파일 접미사 (기본값: _complete)")
        sys.exit(1)

    if not os.path.exists(input_path):
        print(f"오류: 입력 파일을 찾을 수 없습니다 - {input_path}")
        sys.exit(1)

    output_path = get_output_path(input_path, explicit_output)
    result = process_json(input_path, output_path)

    if not result["success"]:
        sys.exit(1)

if __name__ == "__main__":
    main()
