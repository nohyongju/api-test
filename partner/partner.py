import requests
import json
import random

API_URL = "http://localhost:8040/partners"
TOTAL_COUNT = 200000
ATTIC_USER = "admin"

ASSIGNEE_POOL = [
    "adminuser001", "adminuser002", "adminuser003", "adminuser004", "adminuser005", "adminuser006", "adminuser007", "adminuser008", "adminuser009", "adminuser010",
    "adminuser011", "adminuser012", "adminuser013", "adminuser014", "adminuser015", "adminuser016", "adminuser017", "adminuser018", "adminuser019", "adminuser020",
    "adminuser021", "adminuser022", "adminuser023", "adminuser024", "adminuser025", "adminuser026", "adminuser027", "adminuser028", "adminuser029", "adminuser030",
    "adminuser031", "adminuser032", "adminuser033", "adminuser034", "adminuser035", "adminuser036", "adminuser037", "adminuser038", "adminuser039", "adminuser040",
    "adminuser041", "adminuser042", "adminuser043", "adminuser044", "adminuser045", "adminuser046", "adminuser047", "adminuser048", "adminuser049", "adminuser050",
    "adminuser051", "adminuser052", "adminuser053", "adminuser054", "adminuser055", "adminuser056", "adminuser057", "adminuser058", "adminuser059", "adminuser060",
    "adminuser061", "adminuser062", "adminuser063", "adminuser064", "adminuser065", "adminuser066", "adminuser067", "adminuser068", "adminuser069", "adminuser070",
    "adminuser071", "adminuser072", "adminuser073", "adminuser074", "adminuser075", "adminuser076", "adminuser077", "adminuser078", "adminuser079", "adminuser080",
    "adminuser081", "adminuser082", "adminuser083", "adminuser084", "adminuser085", "adminuser086", "adminuser087", "adminuser088", "adminuser089", "adminuser090",
    "adminuser091", "adminuser092", "adminuser093", "adminuser094", "adminuser095", "adminuser096", "adminuser097", "adminuser098", "adminuser099", "adminuser100",
    "adminuser101", "adminuser102", "adminuser103", "adminuser104", "adminuser105", "adminuser106", "adminuser107", "adminuser108", "adminuser109", "adminuser110",
    "adminuser111", "adminuser112", "adminuser113", "adminuser114", "adminuser115", "adminuser116", "adminuser117", "adminuser118", "adminuser119", "adminuser120",
    "adminuser121", "adminuser122", "adminuser123", "adminuser124", "adminuser125", "adminuser126", "adminuser127", "adminuser128", "adminuser129", "adminuser130",
    "adminuser131", "adminuser132", "adminuser133", "adminuser134", "adminuser135", "adminuser136", "adminuser137", "adminuser138", "adminuser139", "adminuser140",
    "adminuser141", "adminuser142", "adminuser143", "adminuser144", "adminuser145", "adminuser146", "adminuser147", "adminuser148", "adminuser149", "adminuser150",
    "adminuser151", "adminuser152", "adminuser153", "adminuser154", "adminuser155", "adminuser156", "adminuser157", "adminuser158", "adminuser159", "adminuser160",
    "adminuser161", "adminuser162", "adminuser163", "adminuser164", "adminuser165", "adminuser166", "adminuser167", "adminuser168", "adminuser169", "adminuser170",
    "adminuser171", "adminuser172", "adminuser173", "adminuser174", "adminuser175", "adminuser176", "adminuser177", "adminuser178", "adminuser179", "adminuser180",
    "adminuser181", "adminuser182", "adminuser183", "adminuser184", "adminuser185", "adminuser186", "adminuser187", "adminuser188", "adminuser189", "adminuser190",
    "adminuser191", "adminuser192", "adminuser193", "adminuser194", "adminuser195", "adminuser196", "adminuser197", "adminuser198", "adminuser199", "adminuser200"
]

MIN_ASSIGNEE = 0
MAX_ASSIGNEE = 5

HEADERS = {
    "Content-Type": "application/json",
    "X-Attic-User": ATTIC_USER
}

def generate_payload(index: int):
    assignee_count = random.randint(MIN_ASSIGNEE, MAX_ASSIGNEE)
    assignees = random.sample(ASSIGNEE_POOL, assignee_count)

    return {
        "name": f"신규사용자{index}",
        "tel": f"018{index:08d}",  # 01000000001 형태 유지
        "email": "",
        "profileUrl": "",
        "groupId": "",
        "assigneeIds": assignees,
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
