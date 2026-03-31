import requests
import json

CENTER_ID = "data01"  # 센터 ID (조절 가능)
API_URL = f"http://localhost:8040/centers/{CENTER_ID}/join"

USER_POOL = [f"bulk{i:03d}" for i in range(1, 101)]  # adminuser001 ~ adminuser100

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": "spectra",
    "X-Attic-Role": "manageCenter"
}


def main():
    success = 0
    fail = 0

    for i, user_id in enumerate(USER_POOL, 1):
        payload = {
            "memberIds": [user_id],
            "memberType": "user"
        }

        try:
            response = requests.put(
                API_URL,
                headers=HEADERS,
                data=json.dumps(payload),
                timeout=5
            )

            if response.status_code in (200, 201):
                success += 1
                print(f"[OK] {i}/{len(USER_POOL)} | {user_id}")
            else:
                fail += 1
                print(f"[FAIL] {i} | {user_id} | status={response.status_code} | body={response.text}")

        except Exception as e:
            fail += 1
            print(f"[ERROR] {i} | {user_id} | {e}")

    print("===== DONE =====")
    print(f"SUCCESS: {success}")
    print(f"FAIL   : {fail}")


if __name__ == "__main__":
    main()
