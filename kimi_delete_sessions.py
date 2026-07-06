"""
Kimi 会话批量删除工具
"""

import requests
import time
import json
import re
from typing import Dict, Optional, List

def parse_fetch_nodejs(raw: str) -> Dict:
    result = {"url": "", "method": "POST", "headers": {}, "cookies": "", "body": ""}
    url_match = re.search(r"""fetch\(\s*["']([^"']+)["']""", raw)
    if url_match:
        result["url"] = url_match.group(1)
    method_match = re.search(r"""["']method["']\s*:\s*["'](\w+)["']""", raw)
    if method_match:
        result["method"] = method_match.group(1).upper()
    headers_block = re.search(r"""["']headers["']\s*:\s*\{([^}]+)\}""", raw, re.DOTALL)
    if headers_block:
        block = headers_block.group(1)
        for m in re.finditer(r"""["']([^"']+)["']\s*:\s*["']([^"']*)["']""", block):
            k, v = m.group(1), m.group(2)
            if k.lower() == 'cookie':
                result["cookies"] = v
            else:
                result["headers"][k] = v
    body_match = re.search(r"""["']body["']\s*:\s*["'](.+?)["']\s*[,}]""", raw, re.DOTALL)
    if body_match:
        result["body"] = body_match.group(1).replace('\\"', '"').replace('\\\\', '\\')
    return result


class KimiDeleter:
    def __init__(self, headers: Dict[str, str], cookie_str: str):
        self.base_url = "https://www.kimi.com"
        self.session = requests.Session()
        for k, v in headers.items():
            if k.lower() not in ("host", "content-length", "cookie"):
                self.session.headers[k] = v
        self.session.headers["content-type"] = "application/json"
        self.session.headers["accept"] = "*/*"
        if cookie_str:
            for part in cookie_str.split(';'):
                part = part.strip()
                if '=' in part:
                    k, v = part.split('=', 1)
                    self.session.cookies.set(k.strip(), v.strip())

    def list_feeds(self, page_token: Optional[str] = None, page_size: int = 50) -> tuple:
        """Returns (list of chat dicts, next_page_token)"""
        url = f"{self.base_url}/apiv2/kimi.gateway.feed.v1.FeedService/ListFeeds"
        payload = {"page_size": page_size}
        if page_token:
            payload["page_token"] = page_token
        try:
            res = self.session.post(url, json=payload)
            if res.status_code != 200:
                print(f"  列表失败: HTTP {res.status_code}")
                return [], None
            data = res.json()
            items = data.get("items", [])
            next_token = data.get("nextPageToken")
            return items, next_token
        except Exception as e:
            print(f"  列表异常: {e}")
            return [], None

    def get_all_chat_ids(self) -> List[str]:
        """Get all chat IDs with pagination"""
        all_ids = []
        page_token = None
        while True:
            items, next_token = self.list_feeds(page_token=page_token)
            if not items:
                break
            for item in items:
                chat = item.get("chat", {})
                chat_id = chat.get("id")
                if chat_id:
                    all_ids.append(chat_id)
            if not next_token:
                break
            page_token = next_token
            time.sleep(0.5)
        return all_ids

    def delete_chat(self, chat_id: str) -> bool:
        url = f"{self.base_url}/apiv2/kimi.chat.v1.ChatService/DeleteChat"
        try:
            res = self.session.post(url, json={"chat_id": chat_id})
            if res.status_code == 200:
                return True
            print(f"    HTTP {res.status_code} {res.text[:80]}")
            return False
        except Exception as e:
            print(f"    异常: {e}")
            return False

    def run(self):
        print("\n获取会话列表...")
        rnd = 0
        while True:
            rnd += 1
            ids = self.get_all_chat_ids()
            if not ids:
                print(f"\n{'✅ 全部删完!' if rnd > 1 else '未找到会话'}")
                return
            print(f"\n第 {rnd} 轮: {len(ids)} 个会话")
            ok = 0
            for i, cid in enumerate(ids, 1):
                print(f"  [{i}/{len(ids)}] {cid}", end="")
                if self.delete_chat(cid):
                    print(" ✓")
                    ok += 1
                else:
                    print(" ✗")
                time.sleep(0.3)
            print(f"  本轮: {ok}/{len(ids)}")
            if ok == 0:
                print("无成功删除，停止")
                break
            print("  等 2 秒...")
            time.sleep(2)


def main():
    print("=" * 55)
    print("  Kimi 会话批量删除工具")
    print("=" * 55)
    print()
    print("请粘贴 fetch (Node.js) 代码:")
    print("  Chrome: 右键请求 -> Copy -> Copy as fetch (Node.js)")
    print("  粘贴完毕后连按两次回车:")
    print()
    
    lines = []
    empty = 0
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "":
            empty += 1
            if empty >= 2:
                break
            lines.append(line)
        else:
            empty = 0
            lines.append(line)
    
    raw = "\n".join(lines).strip()
    if not raw:
        print("错误: 未输入内容")
        return
    
    parsed = parse_fetch_nodejs(raw)
    if not parsed["headers"].get("authorization"):
        print("错误: 未提取到 authorization header")
        return
    
    print(f"\n✓ Auth 已提取")
    
    deleter = KimiDeleter(parsed["headers"], parsed["cookies"])
    
    # Quick test
    print("\n测试获取列表...")
    items, _ = deleter.list_feeds(page_size=3)
    if items:
        print(f"  ✓ 成功，共 {len(items)} 条（示例）")
        for item in items[:3]:
            chat = item.get("chat", {})
            print(f"    {chat.get('id', '?')} - {chat.get('name', '?')[:30]}")
    else:
        print("  ✗ 列表为空或请求失败")
        return
    
    all_ids = deleter.get_all_chat_ids()
    print(f"\n共找到 {len(all_ids)} 个会话")
    
    confirm = input("确认全部删除? (yes): ").strip().lower()
    if confirm != "yes":
        print("已取消")
        return
    
    deleter.run()


if __name__ == "__main__":
    main()
