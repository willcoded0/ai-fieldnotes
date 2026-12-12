(() => {
  'use strict';
  const toggle = document.getElementById('assistant-toggle');
  const panel = document.getElementById('assistant-panel');
  const form = document.getElementById('assistant-form');
  if (!toggle || !panel || !form) return;
  const input = document.getElementById('assistant-input');
  const send = document.getElementById('assistant-send');
  const status = document.getElementById('assistant-status');
  const history = document.getElementById('assistant-history');
  const samples = Array.from(panel.querySelectorAll('.assistant-samples button'));
  let messages = [];
  let busy = false;
  const show = (open) => {
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    (open ? input : toggle).focus();
  };
  toggle.hidden = false;
  toggle.addEventListener('click', () => show(panel.hidden));
  document.getElementById('assistant-close').addEventListener('click', () => show(false));
  panel.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') { event.preventDefault(); show(false); }
  });
  samples.forEach((button) => button.addEventListener('click', () => {
    if (busy) return;
    input.value = button.textContent;
    input.focus();
  }));
  function render() {
    history.replaceChildren();
    messages.forEach((message) => {
      const item = document.createElement('li');
      const label = document.createElement('strong');
      const text = document.createElement('p');
      label.textContent = message.role === 'user' ? 'You'
        : message.source === 'published-portfolio' ? 'Portfolio facts (AI offline)' : 'William’s AI guide';
      text.textContent = message.content;
      item.append(label, text);
      history.append(item);
    });
    history.scrollTop = history.scrollHeight;
  }
  function setBusy(value) {
    busy = value;
    input.disabled = value;
    send.disabled = value;
    samples.forEach((button) => { button.disabled = value; });
    form.setAttribute('aria-busy', String(value));
  }
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const question = input.value.trim().slice(0, 1000);
    if (busy || !question) return;
    const pending = [...messages, { role: 'user', content: question }].slice(-8);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 35000);
    setBusy(true);
    status.textContent = 'Looking through William’s field notes…';
    try {
      const response = await fetch(form.action, {
        method: 'POST', credentials: 'same-origin', signal: controller.signal,
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value },
        body: JSON.stringify({ messages: pending })
      });
      const data = await response.json();
      if (!response.ok || !data || data.error || typeof data.reply !== 'string' || !data.reply.trim()) {
        throw new Error('Unavailable');
      }
      messages = [...pending, { role: 'assistant', content: data.reply.slice(0, 1000), source: data.source }].slice(-8);
      render();
      input.value = '';
      status.textContent = data.notice || 'Answer ready. You can ask a follow-up question.';
    } catch (error) {
      status.textContent = error.name === 'AbortError'
        ? 'The guide took too long to respond. Your question is saved below. Please try again.'
        : 'The guide is unavailable right now. Your question is saved below. Please try again or use the Contact page.';
    } finally {
      clearTimeout(timer);
      setBusy(false);
      if (!panel.hidden && (panel.contains(document.activeElement) || document.activeElement === document.body)) input.focus();
    }
  });
})();
