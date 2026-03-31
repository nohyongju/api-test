import requests

BASE_URL = "http://localhost:8040"
SEARCH_PATH = "/search/messages"
LIMIT = 50
TEXT = "공유"

HEADERS = {
    "X-Attic-User": "bulk001",
    "X-Attic-Role": "readGroupTalkCenter,readCenter",
    "X-Attic-Authority": "INTERNAL"
}


def search_messages(time_offset: int):
    url = f"{BASE_URL}{SEARCH_PATH}?limit={LIMIT}&text={TEXT}&timeOffset={time_offset}"
    print(f"[REQUEST] GET {url}")

    response = requests.get(url, headers=HEADERS, timeout=10)

    if response.status_code != 200:
        raise Exception(f"status={response.status_code} | body={response.text}")

    return response.json()


def main():
    time_offset = -1
    total = 0
    page = 1

    while True:
        try:
            data = search_messages(time_offset)
        except Exception as e:
            print(f"[ERROR] page={page} | {e}")
            break

        items = data.get("list", [])
        count = len(items)
        total += count
        print(f"[RESPONSE] page={page} | count={count} | total_so_far={total}")

        if count == 0:
            print("[DONE] 더 이상 데이터가 없습니다.")
            break

        next_offset = data.get("next")

        if next_offset is None or next_offset == -1 or next_offset == time_offset:
            print("[DONE] 더 이상 데이터가 없습니다.")
            break

        time_offset = next_offset
        page += 1

    print(f"===== FINISHED | total={total} =====")


if __name__ == "__main__":
    main()
