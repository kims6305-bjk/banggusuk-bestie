#!/usr/bin/env python3
"""처음 설정 도우미: 물어보는 대로 답하면 config.toml 과 config.env 를 만들어요."""
import getpass, json, os, re, sys, urllib.request
import bot
def ask(q, d=""): return input(f"{q}{f' [{d}]' if d else ''}: ").strip() or d
def put(text, key, val):
    """설명 주석은 그대로 두고 값만 바꿈."""
    return re.sub(rf"""(?m)^({key}\s*=\s*)("(?:\\.|[^"\\])*"|\[[^\]]*\]|[^\s#]+)""", lambda m: m[1] + val, text, count=1)
def main():
    cfg, env = bot.path("config.toml"), bot.path("config.env")
    text = open(cfg if os.path.exists(cfg) else bot.path("config.example.toml"), encoding="utf-8-sig").read()
    print("\n— AI 친구 봇 설정 — (그냥 Enter 를 누르면 [ ] 안의 값을 그대로 써요)\n")
    cur = bot.tomllib.loads(text)
    text = put(text, "name", json.dumps(ask("내 이름(캐릭터가 부를 이름)", cur["user"].get("name", "")), ensure_ascii=False))
    ids = ask("내 텔레그램 번호 (모르면 Enter, 나중에 봇에게 /start)", ", ".join(map(str, cur["user"].get("allowed_ids", []))))
    text = put(text, "allowed_ids", "[" + ", ".join(re.findall(r"\d+", ids)) + "]")
    url = ask("AI 모델 서버 주소", cur["llm"].get("base_url", "")).rstrip("/"); text = put(text, "base_url", json.dumps(url))
    try:
        with urllib.request.urlopen(url + "/models", timeout=5) as r: names = [m["id"] for m in json.load(r).get("data", [])]
        for i, n in enumerate(names, 1): print(f"  {i}. {n}")
        n = ask("쓸 모델 번호", "1"); text = put(text, "model", json.dumps(names[int(n) - 1]))
    except Exception: print("  (서버에 연결 못 했어요. 나중에 config.toml 의 model 에 적어도 돼요)")
    bot.tomllib.loads(text); open(cfg, "w", encoding="utf-8").write(text)
    sec = bot.secrets(); print("\n텔레그램 @BotFather 에서 /newbot 으로 캐릭터마다 봇을 하나씩 만들고 토큰을 붙여넣으세요. (화면에는 안 보여요. 안 쓸 캐릭터는 Enter)")
    for cid, c in bot.characters().items():
        k = f"TOKEN_{cid.upper()}"; t = getpass.getpass(f"{c['name']} 토큰{' (이미 있음, 그대로 두려면 Enter)' if sec.get(k) else ''}: ").strip()
        if t: sec[k] = t
    fd = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f: f.write("# 비밀 파일: 남에게 보내거나 올리지 마세요\n" + "".join(f"{k}={v}\n" for k, v in sec.items()))
    print("\n✅ 끝! python3 bot.py 로 켜세요.")
if __name__ == "__main__":
    try: main()
    except (KeyboardInterrupt, EOFError): print("\n그만뒀어요.")
