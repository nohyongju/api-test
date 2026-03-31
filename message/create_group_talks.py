import requests
import json
import random

API_URL = "http://localhost:8040/groupTalks"
TOTAL_COUNT = 10  # 생성할 그룹대화방 수 (조절 가능)

PARTITION_ID = "spectra"
APP_CHANNEL_ID = "pc"

USER_POOL = [f"adminuser{i:03d}" for i in range(1, 101)]  # adminuser001 ~ adminuser100

MAX_MEMBERS = 10  # 최대 멤버 수 (조절 가능)

HEADERS = {
    "Content-Type": "application/json"
}

def generate_payload(index: int):
    # assigneeId와 memberIds가 겹치지 않도록 선택
    member_count = random.randint(1, MAX_MEMBERS)
    selected = random.sample(USER_POOL, member_count + 1)  # +1 for assignee

    assignee_id = selected[0]
    member_ids = selected[1:]

    title = f"업무협의방 {index}"

    return {
        "partitionId": PARTITION_ID,
        "appChannelId": APP_CHANNEL_ID,
        "title": title,
        "assigneeId": assignee_id,
        "memberIds": member_ids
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
                print(f"[OK] {i}/{TOTAL_COUNT} | title={payload['title']} | assignee={payload['assigneeId']} | members={len(payload['memberIds'])}")
            else:
                fail += 1
                print(f"[FAIL] {i} | status={response.status_code} | body={response.text}")

        except Exception as e:
            fail += 1
            print(f"[ERROR] {i} | {e}")

    print("===== DONE =====")
    print(f"SUCCESS: {success}")
    print(f"FAIL   : {fail}")

if __name__ == "__main__":
    main()
