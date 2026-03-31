import requests
import json
import random

GROUP_TALK_URL = "http://localhost:8040/groupTalks"
MESSAGE_URL = "http://localhost:8010/groupChannels/{ticket_id}/messages"

ROOM_COUNT = 11000       # 생성할 그룹대화방 수 (조절 가능)
MESSAGE_COUNT = 1   # 방별 메시지 수 (조절 가능)

PARTITION_ID = "data01"
APP_CHANNEL_ID = "pc"

USER_POOL = [f"bulk{i:03d}" for i in range(1, 101)]  # bulk001 ~ bulk100
MAX_MEMBERS = 10  # 최대 멤버 수 (조절 가능)

GROUP_TALK_HEADERS = {
    "Content-Type": "application/json"
}


def create_room(index: int):
    member_count = random.randint(1, MAX_MEMBERS)
    selected = random.sample(USER_POOL, member_count + 1)  # +1 for assignee

    assignee_id = selected[0]
    member_ids = selected[1:]

    payload = {
        "partitionId": PARTITION_ID,
        "appChannelId": APP_CHANNEL_ID,
        "title": f"개발 공지 대화방 {index}",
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
        "message": f"({msg_index}) 신규 공지 대화방. 협업 관련해서 중요한 논의 내용을 공유합니다. ",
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


def main():
    room_success = 0
    room_fail = 0
    msg_success = 0
    msg_fail = 0
    msg_index = 1  # 방이 바뀌어도 계속 증가

    for i in range(1, ROOM_COUNT + 1):
        # 대화방 생성
        try:
            ticket_id, participants, title = create_room(i)
            room_success += 1
            print(f"[ROOM OK] {i}/{ROOM_COUNT} | title={title} | ticketId={ticket_id} | participants={len(participants)}")
        except Exception as e:
            room_fail += 1
            print(f"[ROOM FAIL] {i} | {e}")
            msg_index += MESSAGE_COUNT  # 실패한 방의 인덱스도 건너뜀
            continue

        # 메시지 등록
        for j in range(MESSAGE_COUNT):
            user_id = participants[j % len(participants)]  # 참여자 순환
            try:
                send_message(ticket_id, user_id, msg_index)
                msg_success += 1
            except Exception as e:
                msg_fail += 1
                print(f"[MSG FAIL] room={i} | msg_index={msg_index} | {e}")
            msg_index += 1

        print(f"  -> 메시지 등록 완료 | room={i} | ticketId={ticket_id} | msg {msg_index - MESSAGE_COUNT} ~ {msg_index - 1}")

    print("===== DONE =====")
    print(f"ROOM    | SUCCESS: {room_success}, FAIL: {room_fail}")
    print(f"MESSAGE | SUCCESS: {msg_success}, FAIL: {msg_fail}")


if __name__ == "__main__":
    main()
