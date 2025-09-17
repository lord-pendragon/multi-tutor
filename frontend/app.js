const inputField = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const chatWindow = document.getElementById('chat-window');

function appendMessage(content, type) {
  const msg = document.createElement('div');
  msg.className = `message ${type}`;
  msg.innerText = content;
  chatWindow.appendChild(msg);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function pctOrNA(val){
  return val === null ? 'N/A' : (val*100).toFixed(0)+'%';
}

async function sendMessage() {
  const userText = inputField.value.trim();
  if (!userText) return;

  appendMessage(userText, 'user');
  inputField.value = '';

  try {
    const chatResp = await fetch('http://localhost:8000/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: userText,
        sent_at: Date.now() / 1000  
      })
    });
    const chatData = await chatResp.json();
    appendMessage(chatData.reply, 'bot');

    const curResp = await fetch('http://localhost:8000/current_metrics');
    const cur     = await curResp.json();
    document.getElementById('global-bar').textContent = `RAR: ${pctOrNA(cur.RAR)}   |   UTR: ${pctOrNA(cur.UTR)}`;

    const trResp  = await fetch('http://localhost:8000/metrics_trace');
    const trace   = await trResp.json();

    const lines = trace.map(s =>
      `${s.turn.toString().padStart(2)}: `
    + `RAR ${pctOrNA(s.RAR)}, `
    + `UTR ${pctOrNA(s.UTR)}, `
    + `${s.aligned ? 'OK' : 'BAD'}, `
    + (s.engaged === null ? '' : (s.engaged ? 'ENGAGED' : 'DISENGAGED')) + ', '
    );
    document.getElementById('trace-view').textContent = lines.join('\n');
    

    document.getElementById('trace-col').scrollTop =
            document.getElementById('trace-col').scrollHeight;


  } catch (error) {
    appendMessage("❌ Error connecting to server", 'bot');
    console.error(error);
  }
}



sendBtn.addEventListener('click', sendMessage);
inputField.addEventListener('keypress', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

