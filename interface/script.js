const messagesEl = document.getElementById('messages');
const inputEl    = document.getElementById('msgInput');
const sendBtn    = document.getElementById('sendBtn');
const chatArea   = document.getElementById('chatArea');
const suggestEl  = document.getElementById('suggestions');

const sender_id = 'user_' + Math.random().toString(36).slice(2, 8);

// Data atual
document.getElementById('dateDivider').textContent =
  new Date().toLocaleDateString('pt-BR', {
    weekday: 'long', day: 'numeric', month: 'long'
  });

// Mensagem inicial
window.addEventListener('load', () => {
  setTimeout(() => {
    addBotMessage('Olá! Posso te ajudar a encontrar livros, dar recomendações ou mostrar sinopses.');
  }, 400);
});

function now() {
  return new Date().toLocaleTimeString('pt-BR', {
    hour: '2-digit', minute: '2-digit'
  });
}

function addMessage(text, role) {
  if (!text) return;

  const wrap = document.createElement('div');
  wrap.className = `message ${role}`;

  const avatar = document.createElement('div');
  avatar.className = `avatar ${role}`;
  avatar.textContent = role === 'bot' ? 'B' : 'Eu';

  const col = document.createElement('div');

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;

  const time = document.createElement('div');
  time.className = 'bubble-time';
  time.textContent = now();

  col.appendChild(bubble);
  col.appendChild(time);
  wrap.appendChild(avatar);
  wrap.appendChild(col);
  messagesEl.appendChild(wrap);

  scrollDown();
}

function addBotMessage(text)  { addMessage(text, 'bot'); }
function addUserMessage(text) { addMessage(text, 'user'); }

function showTyping() {
  const wrap = document.createElement('div');
  wrap.className = 'message bot';
  wrap.id = 'typing';

  const avatar = document.createElement('div');
  avatar.className = 'avatar bot';
  avatar.textContent = 'B';

  const typing = document.createElement('div');
  typing.className = 'typing';
  typing.innerHTML = '<span></span><span></span><span></span>';

  wrap.appendChild(avatar);
  wrap.appendChild(typing);
  messagesEl.appendChild(wrap);

  scrollDown();
}

function removeTyping() {
  const t = document.getElementById('typing');
  if (t) t.remove();
}

function scrollDown() {
  setTimeout(() => {
    chatArea.scrollTop = chatArea.scrollHeight;
  }, 50);
}

// 🔥 FUNÇÃO PRINCIPAL MELHORADA
async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;

  addUserMessage(text);
  inputEl.value = '';
  autoResize(inputEl);
  sendBtn.disabled = true;
  suggestEl.style.display = 'none';
  showTyping();

  const url = "http://localhost:5005/webhooks/rest/webhook";

  try {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        sender: sender_id,
        message: text
      })
    });

    if (!res.ok) throw new Error('Erro HTTP ' + res.status);

    const data = await res.json();
    removeTyping();

    if (Array.isArray(data) && data.length > 0) {

      data.forEach((msg, i) => {
        setTimeout(() => {

          // 🔥 TRATA DIFERENTES TIPOS
          if (msg.text) {
            addBotMessage(msg.text);
          } else if (msg.image) {
            addBotMessage("📷 Imagem: " + msg.image);
          } else if (msg.buttons) {
            addBotMessage("Escolha uma opção:");
          } else {
            addBotMessage(" Recebi uma resposta, mas não consegui exibir.");
          }

        }, i * 300);
      });

    } else {
      addBotMessage(" Não entendi muito bem. Tente perguntar de outra forma.");
    }

  } catch (err) {
    removeTyping();
    addBotMessage(" Não foi possível conectar ao servidor Rasa.\nVerifique se ele está rodando.");
  }

  sendBtn.disabled = false;
  inputEl.focus();
}

function handleKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}

function useSuggestion(btn) {
  inputEl.value = btn.textContent.trim();
  autoResize(inputEl);
  inputEl.focus();
  sendMessage();
}