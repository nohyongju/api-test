import requests
import json

API_URL = "http://localhost:8040/members"
TOTAL_COUNT = 100  # 생성할 멤버 수 (조절 가능)

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": "adminuser060",
    "X-Attic-Role": "manageMember"
}


def generate_payload(index: int):
    return {
        "userId": f"bulk{index:03d}",
        "password": "1",
        "name": f"대량사용자{index}",
        "customType": "admin",
        "roleGroupId": "ADMIN",
        "centerIds": ["data01"]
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
                print(f"[OK] {i}/{TOTAL_COUNT} | userId={payload['userId']} | name={payload['name']}")
            else:
                fail += 1
                print(f"[FAIL] {i} | userId={payload['userId']} | status={response.status_code} | body={response.text}")

        except Exception as e:
            fail += 1
            print(f"[ERROR] {i} | userId={payload['userId']} | {e}")

    print("===== DONE =====")
    print(f"SUCCESS: {success}")
    print(f"FAIL   : {fail}")


if __name__ == "__main__":
    main()
