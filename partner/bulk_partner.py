import requests
import json

API_URL = "http://localhost:8040/partners"
TOTAL_COUNT = 200000
ATTIC_USER = "admin"

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": ATTIC_USER
}

def generate_payload(index: int):
    return {
        "name": f"신규파트너{index}",
        "tel": f"018{index:08d}",
        "email": "",
        "profileUrl": "",
        "groupId": "",
        "assigneeIds": [],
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

        if i % 1000 == 0:
            print(f"[PROGRESS] {i}/{TOTAL_COUNT} | success={success}, fail={fail}")

    print("===== DONE =====")
    print(f"SUCCESS: {success}")
    print(f"FAIL   : {fail}")

if __name__ == "__main__":
    main()
