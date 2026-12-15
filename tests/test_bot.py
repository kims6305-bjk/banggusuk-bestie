"""가짜 텔레그램·가짜 AI 서버로 처음부터 끝까지 시험 (인터넷·토큰 필요 없음). TEST_LLM=주소 를 주면 그 AI 로 시험."""
import http.server, json, os, shutil, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ME = 777
box = {"jw": [], "hj": []}; sent = []; prompts = []; down = [False]; cut = [False]; uid = [100]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, d, code=200):
        b = json.dumps(d).encode(); self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self.out({"data": [{"id": "fake-model"}]})
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "chat/completions" in self.path:
            prompts.append(b)
            if down[0]: return self.out({}, 500)
            sysm = b["messages"][0]["content"]
            t = "- 춘천에 산다\n- 카드 1234 5678 1234 5678" if "오래 기억할 사실" in sysm else "비밀 생각</think>나래: 안녕!\n도담: 나도!" if "'나래'라는" in sysm else "반가워요."
            if cut[0]: return self.out({"choices": [{"finish_reason": "length", "message": {"content": "The user is saying"}}]})
            return self.out({"choices": [{"finish_reason": "stop", "message": {"content": t}}]})
        tok = self.path.split("/")[1][3:]; meth = self.path.split("/")[2].split("?")[0]
        if meth == "getMe": return self.out({"ok": True, "result": {"username": tok + "_bot"}})
        if meth == "getUpdates":
            q = [u for u in box[tok] if u["update_id"] >= b["offset"]]
            if not q: time.sleep(.1)
            return self.out({"ok": True, "result": q})
        if meth == "sendMessage": sent.append((tok, b["chat_id"], b["text"]))
        self.out({"ok": True, "result": True})
def push(text, who=("jw",), chat=None, user=ME, age=0):
    for t in who:
        uid[0] += 1; box[t].append({"update_id": uid[0], "message": {"message_id": uid[0], "date": int(time.time()) - age, "text": text, "from": {"id": user}, "chat": chat or {"id": user, "type": "private"}}})
def wait(n, sec=8):
    end = time.time() + sec
    while len(sent) < n and time.time() < end: time.sleep(.05)
    time.sleep(.5); r = sent[:]; sent.clear(); return r
ok = bad = 0
def check(name, cond, got=""):
    global ok, bad
    ok, bad = ok + bool(cond), bad + (not cond); print("✅" if cond else "❌", name, "" if cond else repr(got)[:300])
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{srv.server_port}"
home = tempfile.mkdtemp(); shutil.copytree(f"{ROOT}/characters", f"{home}/characters"); LIVE = os.environ.get("TEST_LLM"); G = {"id": -5, "type": "group"}
cfg = open(f"{ROOT}/config.example.toml", encoding="utf-8").read().replace("http://127.0.0.1:11434/v1\"\nmodel", (LIVE or U + "/v1") + "\"\nmodel").replace("remember_every = 10", "remember_every = 2").replace('model = ""', f'model = "{os.environ.get("TEST_MODEL", "")}"')
def conf(t): open(f"{home}/config.toml", "w", encoding="utf-8").write(t); time.sleep(.05)
conf(cfg); open(f"{home}/config.env", "w").write("TOKEN_NARAE=jw\nTOKEN_DODAM=hj\n"); log = open(f"{home}/log", "w+")
def start(): return subprocess.Popen([sys.executable, f"{ROOT}/bot.py"], env={**os.environ, "BOT_HOME": home, "TELEGRAM_API": U, "PYTHONUTF8": "1"}, stdout=log, stderr=log)
p = start()
try:
    push("오래된 말", age=9999); push("/start"); r = wait(1); check("처음엔 번호만 알려 줌", len(r) == 1 and "777" in r[0][2], r)
    push("안녕"); check("허락 전에는 답 안 함", wait(1, 2) == [])
    cfg = cfg.replace("allowed_ids = []", "allowed_ids = [777]"); conf(cfg)
    if LIVE:
        for t in ("안녕! 나 춘천 살아", "오늘 일이 너무 많아서 지쳤어", "근데 너 진짜 사람이야?"):
            push(t); print("나:", t); [print("  나래:", x[2]) for x in wait(1, 60)]; time.sleep(1)
        time.sleep(8); push("/memory"); print(wait(1)); push("나래야 도담아 저녁 뭐 먹을까", ("jw", "hj"), G); [print(" ", x) for x in wait(2, 60)]
    else:
        push("안녕"); r = wait(1); check("허락하면 바로 답하고, 생각·이름표·남의 말은 빠짐", r == [("jw", 777, "안녕!")], r)
        push("남이야", user=1); check("다른 사람에겐 답 안 함", wait(1, 2) == [])
        push("나 춘천 살아"); wait(1); time.sleep(.5); push("/memory"); r = wait(1); check("기억 메모, 카드번호는 안 적음", r and "춘천" in r[0][2] and "1234" not in r[0][2], r)
        push("/forget 1"); wait(1); push("/memory"); r = wait(1); check("기억 지우기", r and "없어요" in r[0][2], r)
        push("도담아 안녕", ("jw", "hj"), G); r = wait(1, 10); check("단톡: 부른 캐릭터만 한 번 답함", r == [("hj", -5, "반가워요.")], r)
        push("나래 도담 안녕", ("jw", "hj"), G); r = wait(2, 10); check("단톡: 둘 다 부르면 부른 순서로", [x[0] for x in r] == ["jw", "hj"], r)
        push("심심해", ("jw", "hj"), G); r = wait(1, 10); check("단톡: 안 불러도 한 명은 답함", 1 <= len(r) <= 2, r)
        f = f"{home}/characters/narae.toml"; t = open(f, encoding="utf-8").read(); open(f, "w", encoding="utf-8").write(t.replace("털털하고", "아주 엉뚱하고")); push("뭐해"); wait(1); check("캐릭터 고치면 다시 안 켜도 적용", "아주 엉뚱하고" in prompts[-1]["messages"][0]["content"] or "아주 엉뚱하고" in prompts[-2]["messages"][0]["content"])
        open(f, "w", encoding="utf-8").write("name = 깨짐"); push("괜찮아?"); r = wait(1); check("잘못 고쳐도 계속 돎", len(r) == 1 and "안녕" in r[0][2], r); open(f, "w", encoding="utf-8").write(t)
        push("/pause"); wait(1); push("자니"); check("쉬기", wait(1, 2) == []); push("/resume"); wait(1)
        down[0] = True; push("안녕"); r = wait(1); check("AI 서버가 죽으면 안내", r and "연결하지 못했어요" in r[0][2], r); down[0] = False
        cut[0] = True; push("안녕"); r = wait(1); check("끊긴 속생각은 안 내보냄", r and "끊겼어요" in r[0][2] and "The user" not in r[0][2], r); cut[0] = False
        sys.path.insert(0, ROOT); import setup; q = 'name = "철수 \\"대장\\""  # 설명'; check("설정을 다시 해도 안 깨짐", setup.put(q, "name", '"영희"') == 'name = "영희"  # 설명')
        p.terminate(); p.wait(); box["jw"].clear(); p = start(); push("/status"); r = wait(1); check("다시 켜도 됨", r and "캐릭터: " in r[0][2], r)
        prompts.clear(); push("이어서"); wait(1); check("다시 켜도 대화가 이어짐", prompts and "나 춘천 살아" in json.dumps(prompts[0], ensure_ascii=False))
        log.flush(); check("화면 기록에 토큰 없음", "botjw" not in open(f"{home}/log").read())
finally:
    p.terminate(); p.wait(); log.flush(); txt = open(f"{home}/log", encoding="utf-8").read()
    if bad or LIVE: print(txt[-1500:])
    shutil.rmtree(home)
print(f"\n통과 {ok} / 실패 {bad}"); sys.exit(bool(bad))
