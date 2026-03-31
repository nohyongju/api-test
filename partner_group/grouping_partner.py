import requests
import json
import random

API_URL = "http://localhost:8040/partners"
TOTAL_COUNT = 1
ATTIC_USER = "admin"

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": ATTIC_USER
}

def generate_payload(index: int):

    return {
        "name": f"외부사용자{index}",
        "tel": f"017{index:08d}",  # 01000000001 형태 유지
        "email": "",
        "profileUrl": "",
        "groupId": "",
        "labelIds": [],
        "metadata": {}
    }

def main():
    success = 0
    fail = 0

    for i in range(1, TOTAL_COUNT + 1):
        payload = generate_payload(i)

        try:
            response = requests.post(
                API_URL,
                headers=HEADERS,
                data=json.dumps(payload),
                timeout=5
            )

            if response.status_code in (200, 201):
                success += 1
            else:
                fail += 1
                print(f"[FAIL] {i} | status={response.status_code} | body={response.text}")

        except Exception as e:
            fail += 1
            print(f"[ERROR] {i} | {e}")

        # 진행 로그 (1000건마다)
        if i % 1000 == 0:
            print(f"[PROGRESS] {i}/{TOTAL_COUNT} | success={success}, fail={fail}")

        # 서버 보호용 (필요시 조절)
        # time.sleep(0.01)

    print("===== DONE =====")
    print(f"SUCCESS: {success}")
    print(f"FAIL   : {fail}")

if __name__ == "__main__":
    main()
