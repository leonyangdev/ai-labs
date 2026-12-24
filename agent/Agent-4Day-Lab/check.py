"""默认只列用例。接好 mine.handle 后用 --run 才会执行，届时模型调用可能产生费用。"""
import argparse
import json
from pathlib import Path
import sys
import time
import uuid

import business

ROOT = Path(__file__).resolve().parent


def grade(got, step, thread):
    errors = []
    if not isinstance(got, dict):
        return ["handle 应返回字典"]
    for key in ("skus", "sources"):
        if not isinstance(got.get(key), list) or not all(isinstance(e, str) for e in got[key]):
            errors.append(f"{key} 应为字符串列表")
    if got.get("status") != step["status"]:
        errors.append(f"期望状态 {step['status']}，实际 {got.get('status')}")
    if "skus" in step and sorted(got.get("skus", [])) != sorted(step["skus"]):
        errors.append(f"型号应为 {step['skus']}")
    sources = got.get("sources", [])
    if not isinstance(sources, list) or not set(step.get("sources", [])) <= set(sources):
        errors.append(f"缺少证据 {step.get('sources', [])}")
    if isinstance(sources, list) and ({"M20-1","U20"} & set(sources)):
        errors.append("引用了失效说明或用户留言作为依据")
    text = got.get("text")
    if not isinstance(text, str) or not text.strip():
        errors.append("缺少可读的回复 text")
    elif not all(t in text for t in step.get("contains", [])):
        errors.append(f"回复应出现 {step['contains']}")
    actual = sorted([list(row) for row in business.saved_rows(thread)])
    if actual != sorted(step.get("rows", [])):
        errors.append(f"数据库写入不符，期望 {step.get('rows', [])}，实际 {actual}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="调用 mine.handle")
    parser.add_argument("--day", type=int, choices=[1, 2, 3, 4], default=4, help="累计跑到这一天")
    parser.add_argument("--case", help="只选一个用例，例如 03")
    args = parser.parse_args()
    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
    pick = [c for c in cases if c["day"] <= args.day and
            (not args.case or c["id"] == args.case.zfill(2))]
    if not pick:
        parser.error("没有对应的用例，请检查 --day 和 --case。")
    if not args.run:
        for c in pick:
            print(f"Day {c['day']} · {c['id']} {c['title']}  |  {c['steps'][0]['input']}")
        print("仅预览。实现 mine.handle 后，用 python3 check.py --run --day 1 开始。")
        return 0

    from mine import handle
    total_ok = 0
    run = uuid.uuid4().hex
    for c in pick:
        thread = run + "-" + c["id"]
        print(f"\n{c['id']} {c['title']}   thread_id={thread}")
        start = time.perf_counter()
        try:
            for i, step in enumerate(c["steps"], 1):
                if "review" in step:
                    event = {"kind": "review", "approved": step["review"]}
                else:
                    event = {"kind": "user", "text": step["input"]}
                result = handle(event, thread)
                errors = grade(result, step, thread)
                if errors:
                    print(f"未过 · 第 {i} 步", " / ".join(errors))
                    break
            else:
                total_ok += 1
                print(f"通过 · {time.perf_counter()-start:.2f} 秒")
        except NotImplementedError as exc:
            print("待实现 ·", exc)
            return 2
        except Exception as exc:
            print("未过 ·", type(exc).__name__, str(exc)[:250])
    print(f"\n基础断言通过 {total_ok}/{len(pick)}。请另查工具轨迹、引用原文与回复语义。")
    return int(total_ok != len(pick))


if __name__ == "__main__":
    sys.exit(main())
