from flask import Flask, request, jsonify, render_template_string, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = "CHANGE_THIS_IN_PRODUCTION"

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AI Chatbot</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body {
    margin:0;
    font-family: 'Segoe UI', sans-serif;
    background: linear-gradient(135deg,#0f172a,#020617);
    color:white;
}
.chat-container {
    max-width:420px;
    margin:30px auto;
    height:650px;
    background: rgba(2,6,23,0.9);
    border-radius:18px;
    display:flex;
    flex-direction:column;
    box-shadow:0 25px 50px rgba(0,0,0,.6);
}
.header {
    padding:18px;
    text-align:center;
    font-weight:600;
    border-bottom:1px solid #1e293b;
}
.chat-box {
    flex:1;
    padding:15px;
    overflow-y:auto;
}
.msg {
    margin:10px 0;
    padding:12px 14px;
    border-radius:14px;
    max-width:75%;
    font-size:14px;
}
.user {
    background:#2563eb;
    margin-left:auto;
}
.bot {
    background:#1e293b;
}
.time {
    font-size:10px;
    opacity:.6;
    margin-top:4px;
}
.input-area {
    display:flex;
    border-top:1px solid #1e293b;
}
input {
    flex:1;
    padding:14px;
    background:none;
    border:none;
    color:white;
    outline:none;
}
button {
    padding:0 22px;
    background:#2563eb;
    border:none;
    color:white;
    cursor:pointer;
}
</style>
</head>
<body>

<div class="chat-container">
    <div class="header">🤖 Smart AI Chatbot</div>
    <div class="chat-box" id="chat"></div>
    <div class="input-area">
        <input id="msg" placeholder="Type your message..." />
        <button onclick="send()">Send</button>
    </div>
</div>

<script>
async function send(){
    let input=document.getElementById("msg");
    let text=input.value.trim();
    if(!text) return;
    add(text,"user");
    input.value="";
    let res=await fetch("/chat",{
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({message:text})
    });
    let data=await res.json();
    add(data.reply,"bot",data.time);
}
function add(text,cls,time){
    let d=document.createElement("div");
    d.className="msg "+cls;
    d.innerHTML=text+(time?'<div class="time">'+time+'</div>':'');
    chat.appendChild(d);
    chat.scrollTop=chat.scrollHeight;
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    session.setdefault("memory", {})
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "")
    memory = session.get("memory", {})

    reply, memory = chatbot_logic(user_msg, memory)
    session["memory"] = memory

    return jsonify({
        "reply": reply,
        "time": datetime.utcnow().strftime("%H:%M")
    })

# ---------------- CHATBOT BRAIN ----------------
def chatbot_logic(msg, memory):
    text = msg.lower()

    if any(w in text for w in ["hi", "hello", "hey"]):
        return "Hello 👋 How can I help you today?", memory

    if "my name is" in text:
        name = msg.split("is")[-1].strip()
        memory["name"] = name
        return f"Nice to meet you, {name} 😊", memory

    if "what is my name" in text:
        return (
            f"Your name is {memory['name']} 😊"
            if "name" in memory else
            "You haven’t told me your name yet."
        ), memory

    if "what can you do" in text or "help" in text:
        return (
            "I can help you with:\n"
            "• General questions\n"
            "• AI & Python guidance\n"
            "• Project ideas\n"
            "• Customer support queries\n"
            "• Tech explanations",
            memory
        ), memory

    if "who are you" in text:
        return "I’m a real-world AI chatbot built with Flask 🤖", memory

    if any(w in text for w in ["bye", "goodbye"]):
        return "Goodbye 👋 Feel free to come back anytime!", memory

    return (
        "I understand what you’re asking 🤔\n"
        "Can you please explain a little more?",
        memory
    ), memory

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
