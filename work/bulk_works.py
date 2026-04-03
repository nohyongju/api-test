import requests
import json
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "http://localhost:8040/works"
TOTAL_COUNT = 1000
ATTIC_USER = "worker11"
MAX_WORKERS = 20  # 동시 요청 수 (서버 부하에 따라 조절)

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": ATTIC_USER,
}

ASSIGNEE_POOL = [f"worker{i:02d}" for i in range(1, 12)]  # worker01 ~ worker11

REQUESTER_ID = "7f0e003e-c419-4710-b659-0ed304d09dcb"

STATUSES = ["new"]
PRIORITIES = ["low"]

TITLES = [
    "문의드립니다.",
    "오류가 발생했어요.",
    "처리 부탁드립니다.",
    "확인 요청드립니다.",
    "업무 등록합니다.",
    "긴급 처리 요청",
    "검토 부탁드립니다.",
    "진행 상황 공유드립니다.",
    "수정 요청드립니다.",
    "라라라~ 입니당.",
]

CONTENTS = [
    "후후후 안녕하세용?",
    "빠른 처리 부탁드립니다.",
    "내용을 확인해 주세요.",
    "관련 내용을 공유드립니다.",
    "문제가 발생하여 등록합니다.",
    "검토 후 회신 부탁드립니다.",
    "해당 건 처리 요청드립니다.",
    "자세한 내용은 첨부를 확인해 주세요.",
    "업무 처리 관련 요청입니다.",
    "신속한 조치 부탁드립니다.",
]

# dueDate 범위: 현재~약 6개월 후 (ms)
DUE_DATE_MIN = 1743638400000   # 2025-04-03
DUE_DATE_MAX = 1828610774989   # 2027-12-07


def generate_payload(index: int) -> dict:
    return {
        "title": f"[{index:05d}] {random.choice(TITLES)}",
        "content": random.choice(CONTENTS),
        "status": random.choice(STATUSES),
        "priority": random.choice(PRIORITIES),
        "requester": {
            "id": REQUESTER_ID,
            "userType": "customer"
        },
        "assignee": {
            "id": random.choice(ASSIGNEE_POOL),
            "userType": "agent"
        },
        "dueDate": random.randint(DUE_DATE_MIN, DUE_DATE_MAX),
    }


def post_work(index: int) -> bool:
    payload = generate_payload(index)
    try:
        response = requests.post(
            API_URL,
            headers=HEADERS,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            timeout=10,
        )
        if response.status_code in (200, 201):
            return True
        print(f"[FAIL] {index} | status={response.status_code} | body={response.text[:200]}")
        return False
    except Exception as e:
        print(f"[ERROR] {index} | {e}")
        return False


def main():
    success = 0
    fail = 0
    lock = threading.Lock()

    print(f"[START] 총 {TOTAL_COUNT}건 등록 시작 (workers={MAX_WORKERS})")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(post_work, i): i for i in range(1, TOTAL_COUNT + 1)}
        done_count = 0
        for future in as_completed(futures):
            result = future.result()
            with lock:
                if result:
                    success += 1
                else:
                    fail += 1
                done_count += 1
                if done_count % 500 == 0:
                    print(f"[PROGRESS] {done_count}/{TOTAL_COUNT} | success={success}, fail={fail}")

    print(f"\n===== DONE =====")
    print(f"총 요청  : {TOTAL_COUNT}")
    print(f"SUCCESS  : {success}")
    print(f"FAIL     : {fail}")


if __name__ == "__main__":
    main()
