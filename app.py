import os
from flask import Flask, request, jsonify, render_template_string
from google import genai

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

conversations = {}

SYSTEM_INSTRUCTION = (
    "أنت CYVORA AI، مساعد ذكي عربي ودود، دقيق، ومنظم، تم تطويره بواسطة داود حسن المشيخي. "
    "أجب بوضوح واختصار مفيد وباللغة العربية ما لم يطلب المستخدم لغة أخرى."
)

HTML_PAGE = """
<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CYVORA AI</title>
  <style>
    :root {
      --bg: #070b14;
      --card: #0f172a;
      --box: #090d16;
      --gold: #eab308;
      --gold-hover: #facc15;
      --text: #f8fafc;
      --muted: #94a3b8;
      --border: #1e293b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Tahoma, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
    }
    .panel {
      width: 100%;
      max-width: 640px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.45);
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      gap: 10px;
      flex-wrap: wrap;
    }
    .title {
      margin: 0;
      font-size: 22px;
      font-weight: bold;
      color: var(--gold);
    }
    .subtitle {
      margin: 4px 0 0;
      font-size: 13px;
      color: var(--muted);
    }
    .user-badge {
      font-size: 12px;
      color: #cbd5e1;
      background: var(--box);
      border: 1px solid var(--border);
      padding: 6px 10px;
      border-radius: 8px;
      direction: ltr;
    }
    .chat-box {
      height: 360px;
      overflow-y: auto;
      background: var(--box);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
      margin-bottom: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .msg {
      padding: 10px 14px;
      border-radius: 12px;
      max-width: 88%;
      line-height: 1.65;
      white-space: pre-wrap;
      word-wrap: break-word;
      font-size: 14px;
    }
    .msg.user {
      align-self: flex-start;
      background: #1e293b;
      border: 1px solid #334155;
    }
    .msg.bot {
      align-self: flex-end;
      background: #172033;
      border: 1px solid rgba(234, 179, 8, 0.35);
    }
    .controls {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    input[type="text"] {
      flex: 1;
      background: var(--box);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 14px;
      outline: none;
    }
    input[type="text"]:focus {
      border-color: var(--gold);
    }
    button {
      background: var(--gold);
      color: #090d16;
      border: none;
      border-radius: 10px;
      padding: 12px 18px;
      font-size: 14px;
      font-weight: bold;
      cursor: pointer;
    }
    button:hover {
      background: var(--gold-hover);
    }
    button:disabled {
      opacity: 0.6;
      cursor: not-allowed;
    }
  </style>
</head>
<body>
  <div class="panel">
    <div class="header">
      <div>
        <h1 class="title">CYVORA AI</h1>
        <p class="subtitle">تطوير: داود حسن المشيخي</p>
      </div>
      <div class="user-badge" id="userBadge">ID: ...</div>
    </div>

    <div class="chat-box" id="chatBox">
      <div class="msg bot">أهلاً بك في CYVORA AI. اكتب سؤالك أو رسالتك للبدء.</div>
    </div>

    <form class="controls" id="chatForm">
      <button type="submit" id="sendBtn">إرسال</button>
      <input type="text" id="msgInput" placeholder="اكتب رسالتك هنا..." autocomplete="off" required>
    </form>
  </div>

  <script>
    const STORAGE_KEY = "cyvora_ai_user_id";
    let userId = localStorage.getItem(STORAGE_KEY);
    if (!userId) {
      userId = "user_" + Math.random().toString(36).substring(2, 10);
      localStorage.setItem(STORAGE_KEY, userId);
    }
    document.getElementById("userBadge").textContent = userId;

    const chatBox = document.getElementById("chatBox");
    const chatForm = document.getElementById("chatForm");
    const msgInput = document.getElementById("msgInput");
    const sendBtn = document.getElementById("sendBtn");

    function appendMessage(text, sender) {
      const div = document.createElement("div");
      div.className = "msg " + sender;
      div.textContent = text;
      chatBox.appendChild(div);
      chatBox.scrollTop = chatBox.scrollHeight;
      return div;
    }

    chatForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = msgInput.value.trim();
      if (!text) return;

      appendMessage(text, "user");
      msgInput.value = "";
      msgInput.disabled = true;
      sendBtn.disabled = true;

      const thinkingMsg = appendMessage("جاري التفكير...", "bot");

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ user_id: userId, message: text })
        });
        const data = await res.json();
        thinkingMsg.textContent = data.reply || data.combined_reply || "تعذر الحصول على رد الآن.";
      } catch (err) {
        thinkingMsg.textContent = "حدث خطأ في الاتصال بالخادم.";
      } finally {
        msgInput.disabled = false;
        sendBtn.disabled = false;
        msgInput.focus();
      }
    });
  </script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(HTML_PAGE)

@app.post("/api/chat")
def api_chat():
    if not client:
        return jsonify({
            "reply": "لم يتم ضبط GEMINI_API_KEY في متغيرات البيئة على الخادم."
        }), 500

    data = request.get_json(silent=True) or {}
    user_id = str(data.get("user_id") or "guest").strip()[:64]
    message = str(data.get("message") or "").strip()

    if not message:
        return jsonify({"reply": "يرجى كتابة رسالة أولاً."}), 400

    history = conversations.setdefault(user_id, [])
    history.append(f"المستخدم: {message}")
    recent_context = "\n".join(history[-10:])

    try:
        response = client.models.generate_content(
        model="gemini-3.5-flash-lite",

            contents=recent_context,
            config={
                "system_instruction": SYSTEM_INSTRUCTION,
            },
        )
        reply_text = (response.text or "").strip() or "لم أتمكن من صياغة رد واضح."
        history.append(f"المساعد: {reply_text}")
        conversations[user_id] = history[-12:]
        return jsonify({
            "reply": reply_text,
            "combined_reply": reply_text
        })
    except Exception as exc:
        return jsonify({
            "reply": f"حدث خطأ أثناء توليد الرد: {exc}"
        }), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
