import hashlib
import json
import time
import requests

ES_URL = "http://localhost:9200"
INDEX_NAME = "cowork_cstalk_search_aggregation"
BULK_URL = f"{ES_URL}/{INDEX_NAME}/_bulk"

HEADERS = {"Content-Type": "application/x-ndjson"}

# ── 설정 ──────────────────────────────────────────────
TALK_COUNT = 10          # 생성할 대화방 수
MESSAGES_PER_TALK = 5   # 대화방당 메시지 수
BATCH_SIZE = 500         # 한 번에 전송할 액션 수 (talk+message 합산)

TENANT_ID = "cowork"
APP_CHANNEL_ID = "pc"
PARTITION_ID = "data01"
# ─────────────────────────────────────────────────────


def make_talk_id(index: int) -> str:
    return f"bulk-talk-{index:06d}-0000-0000-0000-000000000000"


def make_message_id(talk_id: str, msg_index: int) -> str:
    raw = f"{talk_id}::msg::{msg_index}"
    return hashlib.sha256(raw.encode()).hexdigest()


def now_ms() -> int:
    return int(time.time() * 1000)


def build_talk_doc(index: int, base_ts: int) -> dict:
    talk_id = make_talk_id(index)
    ts = base_ts + index
    return {
        "id": talk_id,
        "documentType": "TALK",
        "createdAt": ts,
        "ticketId": talk_id,
        "joinField": {"name": "talk"},
        "partitionId": PARTITION_ID,
        "tenantId": TENANT_ID,
        "appChannelId": APP_CHANNEL_ID,
        "serviceType": "CTALK",
        "talkType": "GROUP_TALK",
        "topicId": "",
        "title": f"bulk 대화방 {index}",
        "requesters": [],
        "requesterMetadata": [],
        "assigneeId": f"bulk{(index % 100):03d}",
        "userCount": 1,
        "closedAt": -1,
        "ticketStatus": {
            "category": "IN_PROGRESS",
            "status": "talking",
            "transitionId": "memberRegister",
            "customAction": "register",
            "includingAssigned": True,
            "metadata": [],
        },
        "searchFilter": [],
        "customMetadata": [],
        "systemMetadata": [],
        "extraMetadata": [],
        "summaryAnswers": [],
        "ticketUsers": [{"userId": f"bulk{(index % 100):03d}", "userRole": "COLLABORATOR"}],
        "lastMessageCreatedAt": ts,
    }


def build_message_doc(talk_id: str, msg_index: int, base_ts: int) -> dict:
    msg_id = make_message_id(talk_id, msg_index)
    ts = base_ts + msg_index
    return {
        "id": msg_id,
        "documentType": "MESSAGE",
        "createdAt": ts,
        "ticketId": talk_id,
        "joinField": {"name": "message", "parent": talk_id},
        "messageId": base_ts * 1000 + msg_index,
        "userId": f"bulk{(msg_index % 100):03d}",
        "messageType": "TEXT",
        "message": f"bulk 테스트 메시지 {msg_index}",
        "metaarray": [],
    }


def send_bulk(actions: list[str]) -> tuple[int, int]:
    body = "\n".join(actions) + "\n"
    resp = requests.post(BULK_URL, headers=HEADERS, data=body.encode("utf-8"), timeout=30)
    if not resp.ok:
        print(f"[ERROR] status={resp.status_code}\n{resp.text[:2000]}")
    resp.raise_for_status()
    result = resp.json()

    success = sum(1 for item in result["items"] if list(item.values())[0].get("result") in ("created", "updated"))
    fail = len(result["items"]) - success
    return success, fail


def main():
    base_ts = now_ms()
    actions: list[str] = []
    total_success = 0
    total_fail = 0
    total_docs = 0

    for talk_idx in range(1, TALK_COUNT + 1):
        talk_id = make_talk_id(talk_idx)
        talk_ts = base_ts + talk_idx * 1000

        # TALK 액션
        meta = json.dumps({"index": {"_id": talk_id, "routing": talk_id}})
        doc = json.dumps(build_talk_doc(talk_idx, talk_ts), ensure_ascii=False)
        actions += [meta, doc]

        # MESSAGE 액션
        for msg_idx in range(1, MESSAGES_PER_TALK + 1):
            msg_id = make_message_id(talk_id, msg_idx)
            meta = json.dumps({"index": {"_id": msg_id, "routing": talk_id}})
            doc = json.dumps(build_message_doc(talk_id, msg_idx, talk_ts + msg_idx * 10), ensure_ascii=False)
            actions += [meta, doc]

        # BATCH_SIZE 초과 시 전송
        if len(actions) >= BATCH_SIZE * 2:
            s, f = send_bulk(actions)
            total_success += s
            total_fail += f
            total_docs += len(actions) // 2
            print(f"[PROGRESS] talk={talk_idx}/{TALK_COUNT} | sent={total_docs} | success={total_success}, fail={total_fail}")
            actions = []

    # 남은 액션 전송
    if actions:
        s, f = send_bulk(actions)
        total_success += s
        total_fail += f
        total_docs += len(actions) // 2

    print("===== DONE =====")
    print(f"TALK    : {TALK_COUNT}")
    print(f"MESSAGE : {TALK_COUNT * MESSAGES_PER_TALK}")
    print(f"SUCCESS : {total_success}")
    print(f"FAIL    : {total_fail}")


if __name__ == "__main__":
    main()
