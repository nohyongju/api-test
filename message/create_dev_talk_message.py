import requests
import json
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

GROUP_TALK_URL = "https://cowork-dev-cstalk.spectra.co.kr/groupTalks"
MESSAGE_URL = "https://cowork-dev-messaging.spectra.co.kr/groupChannels/{ticket_id}/messages"

ROOM_START = 1           # 생성 시작 인덱스 (포함)
ROOM_END = 4000          # 생성 종료 인덱스 (포함)
MESSAGE_COUNT = 1        # 방별 메시지 수 (조절 가능)
WORKER_COUNT = 10        # 병렬 스레드 수 (조절 가능, 서버 부하 보면서 조정)

PARTITION_ID = "yjnoh22c"
APP_CHANNEL_ID = "mobile"

GROUP_TALK_HEADERS = {
    "Content-Type": "application/json"
}


def create_room(index: int):
    assignee_id = "yjnoh2"
    member_ids = ["yjnoh3"]

    payload = {
        "partitionId": PARTITION_ID,
        "appChannelId": APP_CHANNEL_ID,
        "title": f"하이하이 반가워 테스트{index}",
        "assigneeId": assignee_id,
        "memberIds": member_ids
    }

    response = requests.post(
        GROUP_TALK_URL,
        headers=GROUP_TALK_HEADERS,
        data=json.dumps(payload),
        timeout=5
    )

    if response.status_code not in (200, 201):
        raise Exception(f"status={response.status_code} | body={response.text}")

    ticket_id = response.json()["ticketId"]
    participants = [assignee_id] + member_ids

    return ticket_id, participants, payload["title"]


def send_message(ticket_id: str, user_id: str, msg_index: int):
    headers = {
        "Content-Type": "application/json",
        "X-Attic-Application-Id": "btalk",
        "X-Attic-User": user_id
    }

    payload = {
        "messageType": "text",
        "userId": user_id,
        "message": f"({msg_index}) 새로운 내용이야. 이 내용은 필수로 확인하고 참석해주세요 감사합니다. 신규작성. ",
        "markAsRead": False
    }

    response = requests.post(
        MESSAGE_URL.format(ticket_id=ticket_id),
        headers=headers,
        data=json.dumps(payload),
        timeout=5
    )

    if response.status_code not in (200, 201):
        raise Exception(f"status={response.status_code} | body={response.text}")


def process_room(i: int):
    """방 생성 + 메시지 전송을 하나의 작업으로 처리. (i - 1) * MESSAGE_COUNT 기준으로 msg_index 계산"""
    msg_base = (i - 1) * MESSAGE_COUNT + 1

    ticket_id, participants, title = create_room(i)

    for j in range(MESSAGE_COUNT):
        user_id = participants[j % len(participants)]
        send_message(ticket_id, user_id, msg_base + j)

    return i, ticket_id, title, len(participants), msg_base, msg_base + MESSAGE_COUNT - 1


def main():
    room_success = 0
    room_fail = 0
    msg_success = 0
    msg_fail = 0
    total = ROOM_END - ROOM_START + 1

    with ThreadPoolExecutor(max_workers=WORKER_COUNT) as executor:
        futures = {executor.submit(process_room, i): i for i in range(ROOM_START, ROOM_END + 1)}

        for future in as_completed(futures):
            i = futures[future]
            try:
                idx, ticket_id, title, participant_count, msg_from, msg_to = future.result()
                room_success += 1
                msg_success += MESSAGE_COUNT
                print(f"[OK] {idx}/{ROOM_END} | title={title} | ticketId={ticket_id} | participants={participant_count} | msg {msg_from}~{msg_to}")
            except Exception as e:
                room_fail += 1
                msg_fail += MESSAGE_COUNT
                print(f"[FAIL] room={i} | {e}")

    print("===== DONE =====")
    print(f"RANGE   | {ROOM_START} ~ {ROOM_END} (total: {total})")
    print(f"ROOM    | SUCCESS: {room_success}, FAIL: {room_fail}")
    print(f"MESSAGE | SUCCESS: {msg_success}, FAIL: {msg_fail}")


if __name__ == "__main__":
    main()
