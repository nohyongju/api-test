import hashlib
import json
import logging
import random
import time
import requests
from datetime import datetime
from pathlib import Path

ES_URL = "http://localhost:9200"
INDEX_NAME = "cowork_cstalk_search_aggregation"
BULK_URL = f"{ES_URL}/{INDEX_NAME}/_bulk"

HEADERS = {"Content-Type": "application/x-ndjson"}

# ── 설정 ──────────────────────────────────────────────
DATA_DIR = Path("D:/dataset/set")       # 텍스트 파일 디렉토리
TARGET_FILES = ["9_1000만.txt"]  # 특정 파일만 처리할 경우 파일명 입력 (예: ["origin66.txt", "origin67.txt"]), 비워두면 전체 실행
MESSAGES_PER_TALK = 1000                    # 대화방당 메시지 수 (조절 가능)
MAX_TALKS = 10000                           # 생성할 최대 대화방 수 (0이면 무제한)
BATCH_SIZE = 500                            # 한 번에 전송할 doc 수
TALK_ID_PREFIX = "file-talk-03"

TENANT_ID = "cowork"
APP_CHANNEL_ID = "pc"
PARTITION_IDS = ["data01", "data02", "data03", "data04", "data05"]
USER_POOL = [f"adminuser{i:03d}" for i in range(1, 201)]  # adminuser001 ~ adminuser200
# ─────────────────────────────────────────────────────

LOG_FILE = f"fail_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(filename=LOG_FILE, level=logging.ERROR, format="%(message)s")


def pick_talk_users() -> tuple[list[str], str]:
    """최소 1명, 최대 5명 랜덤 선택 후 그 중 1명을 assigneeId로 반환"""
    count = random.randint(1, 5)
    users = random.sample(USER_POOL, count)
    assignee = random.choice(users)
    return users, assignee


def make_talk_id(index: int) -> str:
    return f"{TALK_ID_PREFIX}-{index:06d}-0000-0000-0000-000000000000"


def make_message_id(talk_id: str, msg_index: int) -> str:
    raw = f"{talk_id}::msg::{msg_index}"
    return hashlib.sha256(raw.encode()).hexdigest()


def now_ms() -> int:
    return int(time.time() * 1000)


def build_talk_doc(index: int, ts: int, title: str) -> dict:
    talk_id = make_talk_id(index)
    users, assignee = pick_talk_users()
    return {
        "id": talk_id,
        "documentType": "TALK",
        "createdAt": ts,
        "ticketId": talk_id,
        "joinField": {"name": "talk"},
        "partitionId": random.choice(PARTITION_IDS),
        "tenantId": TENANT_ID,
        "appChannelId": APP_CHANNEL_ID,
        "serviceType": "CTALK",
        "talkType": "GROUP_TALK",
        "topicId": "",
        "title": title,
        "requesters": [],
        "requesterMetadata": [],
        "assigneeId": assignee,
        "userCount": len(users),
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
        "ticketUsers": [{"userId": u, "userRole": "COLLABORATOR"} for u in users],
        "lastMessageCreatedAt": ts,
    }


def build_message_doc(talk_id: str, msg_index: int, ts: int, message: str) -> dict:
    msg_id = make_message_id(talk_id, msg_index)
    return {
        "id": msg_id,
        "documentType": "MESSAGE",
        "createdAt": ts,
        "ticketId": talk_id,
        "joinField": {"name": "message", "parent": talk_id},
        "messageId": ts * 1000 + msg_index,
        "userId": random.choice(USER_POOL),
        "messageType": "TEXT",
        "message": message,
        "metaarray": [],
    }


def send_bulk(actions: list[str]) -> tuple[int, int]:
    body = "\n".join(actions) + "\n"
    resp = requests.post(BULK_URL, headers=HEADERS, data=body.encode("utf-8"), timeout=30)
    if not resp.ok:
        msg = f"[ERROR] status={resp.status_code}\n{resp.text[:2000]}"
        print(f"  {msg}")
        logging.error(msg)
    resp.raise_for_status()
    result = resp.json()
    success = 0
    fail = 0
    for item in result["items"]:
        op, detail = next(iter(item.items()))
        if detail.get("result") in ("created", "updated"):
            success += 1
        else:
            fail += 1
            msg = f"[FAIL] op={op} | _id={detail.get('_id')} | status={detail.get('status')} | error={detail.get('error')}"
            logging.error(msg)
    return success, fail


def flush(actions: list[str], total_success: int, total_fail: int) -> tuple[int, int]:
    if not actions:
        return total_success, total_fail
    s, f = send_bulk(actions)
    return total_success + s, total_fail + f


def main():
    if TARGET_FILES:
        files = sorted([DATA_DIR / f for f in TARGET_FILES if (DATA_DIR / f).exists()])
        missing = [f for f in TARGET_FILES if not (DATA_DIR / f).exists()]
        if missing:
            print(f"[WARN] 파일을 찾을 수 없음: {missing}")
    else:
        files = sorted(DATA_DIR.glob("*.txt"))

    if not files:
        print(f"[ERROR] {DATA_DIR} 에 .txt 파일이 없습니다.")
        return

    print(f"[INFO] 총 {len(files)}개 파일 발견, MESSAGES_PER_TALK={MESSAGES_PER_TALK}, MAX_TALKS={'무제한' if MAX_TALKS == 0 else MAX_TALKS}")

    talk_idx = 0
    total_success = 0
    total_fail = 0
    actions: list[str] = []
    base_ts = now_ms()

    for file_num, filepath in enumerate(files, start=1):
        print(f"\n[FILE {file_num}/{len(files)}] {filepath.name} 처리 중...")
        file_success = 0
        file_fail = 0
        talk_in_file = 0

        with open(filepath, encoding="utf-8", errors="replace") as f:
            msg_buf: list[str] = []

            for line in f:
                line = line.strip()
                if not line:
                    continue
                msg_buf.append(line)

                if len(msg_buf) >= MESSAGES_PER_TALK:
                    if MAX_TALKS and talk_idx >= MAX_TALKS:
                        break
                    talk_idx += 1
                    talk_in_file += 1
                    talk_ts = base_ts + talk_idx * 1000
                    talk_id = make_talk_id(talk_idx)
                    title = f"{filepath.stem} - {talk_in_file}"

                    # TALK doc
                    meta = json.dumps({"index": {"_id": talk_id, "routing": talk_id}})
                    doc = json.dumps(build_talk_doc(talk_idx, talk_ts, title), ensure_ascii=False)
                    actions += [meta, doc]

                    # MESSAGE docs
                    for msg_idx, message in enumerate(msg_buf, start=1):
                        msg_id = make_message_id(talk_id, msg_idx)
                        msg_ts = talk_ts + msg_idx
                        meta = json.dumps({"index": {"_id": msg_id, "routing": talk_id}})
                        doc = json.dumps(build_message_doc(talk_id, msg_idx, msg_ts, message), ensure_ascii=False)
                        actions += [meta, doc]

                        if len(actions) >= BATCH_SIZE * 2:
                            s, f = send_bulk(actions)
                            file_success += s
                            file_fail += f
                            actions = []

                    msg_buf = []
                    print(f"  talk {talk_idx} ({title}) 생성 완료 — 메시지 {MESSAGES_PER_TALK}개")
                    time.sleep(1)

            # 파일 끝 남은 줄 처리
            if msg_buf:
                talk_idx += 1
                talk_in_file += 1
                talk_ts = base_ts + talk_idx * 1000
                talk_id = make_talk_id(talk_idx)
                title = f"{filepath.stem} - {talk_in_file} (마지막)"

                meta = json.dumps({"index": {"_id": talk_id, "routing": talk_id}})
                doc = json.dumps(build_talk_doc(talk_idx, talk_ts, title), ensure_ascii=False)
                actions += [meta, doc]

                for msg_idx, message in enumerate(msg_buf, start=1):
                    msg_id = make_message_id(talk_id, msg_idx)
                    msg_ts = talk_ts + msg_idx
                    meta = json.dumps({"index": {"_id": msg_id, "routing": talk_id}})
                    doc = json.dumps(build_message_doc(talk_id, msg_idx, msg_ts, message), ensure_ascii=False)
                    actions += [meta, doc]

                    if len(actions) >= BATCH_SIZE * 2:
                        s, f = send_bulk(actions)
                        file_success += s
                        file_fail += f
                        actions = []

                print(f"  talk {talk_idx} ({title}) 생성 완료 — 메시지 {len(msg_buf)}개")
                time.sleep(1)

        # 파일 단위 남은 actions flush
        if actions:
            s, f = send_bulk(actions)
            file_success += s
            file_fail += f
            actions = []

        total_success += file_success
        total_fail += file_fail
        print(f"[FILE {file_num}/{len(files)}] {filepath.name} 완료 — talk {talk_in_file}개, success={file_success}, fail={file_fail}")

    print("\n===== DONE =====")
    print(f"총 TALK    : {talk_idx}")
    print(f"총 SUCCESS : {total_success}")
    print(f"총 FAIL    : {total_fail}")
    if total_fail:
        print(f"LOG        : {LOG_FILE}")


if __name__ == "__main__":
    main()
