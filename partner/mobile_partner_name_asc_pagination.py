import requests
import json

API_URL = "http://localhost:8040/mobile/partners"
ATTIC_USER = "adminuser099"
ATTIC_ROLE = "readPartnerAll"
SORT_ORDER = "ascending"

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": ATTIC_USER,
    "X-Attic-Role": ATTIC_ROLE
}


def fetch_page(next_token: str = ""):
    params = {"limit": 100, "sortOrder": SORT_ORDER}
    if next_token:
        params["nextToken"] = next_token

    response = requests.get(API_URL, headers=HEADERS, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def main():
    page = 0
    total = 0
    next_token = ""
    server_total = None

    while True:
        page += 1
        data = fetch_page(next_token)

        # 첫 페이지에서 응답 구조 확인 및 서버 제공 totalCount 추출
        if page == 1:
            print(f"[DEBUG] 응답 키 목록: {list(data.keys())}")
            server_total = data.get("totalCount") or data.get("total") or data.get("count")
            if server_total is not None:
                print(f"[INFO] 서버 제공 전체 건수: {server_total}")

        items = data.get("list", [])
        count = len(items)
        total += count
        next_token = data.get("nextToken", "")

        progress = f"{total}/{server_total}" if server_total is not None else str(total)
        print(f"[PAGE {page:>4}] count={count:>4} | 누적={progress} | nextToken={next_token[:40] + '...' if len(next_token) > 40 else next_token!r}")

        if not next_token:
            break

    print("===== DONE =====")
    print(f"TOTAL PAGES : {page}")
    print(f"TOTAL ITEMS : {total}")
    if server_total is not None:
        match = "OK" if total == server_total else "MISMATCH"
        print(f"SERVER TOTAL: {server_total} [{match}]")


if __name__ == "__main__":
    main()
