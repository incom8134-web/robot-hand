// WebSocket link to the Python control server, with automatic reconnect.
// Messages: server -> {hello, state, error}; panel -> {gesture, tracking, torque, connect, zero, stop}.
let socket = null;
let retry = 500;

export function send(message) {
  if (socket && socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
}

export function connect({ onHello, onState, onError, onStatus }) {
  const url = `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws`;

  function open() {
    socket = new WebSocket(url);
    socket.onopen = () => { retry = 500; onStatus('open'); };
    socket.onclose = () => {
      onStatus('closed');
      setTimeout(open, retry);
      retry = Math.min(retry * 1.7, 5000);
    };
    socket.onmessage = ev => {
      let msg;
      try { msg = JSON.parse(ev.data); } catch (e) { return; }
      if (msg.type === 'state') onState(msg);
      else if (msg.type === 'hello') onHello(msg);
      else if (msg.type === 'error') onError(msg.message);
    };
  }
  open();
}
