export function connect(render) {
  const panel = document.getElementById("panel");
  const stale = document.getElementById("stale");
  let lastUpdate;

  function open() {
    const socket = new WebSocket("ws://" + location.host + "/api/updates");
    socket.onmessage = event => {
      const snapshot = JSON.parse(event.data);
      render(snapshot);
      lastUpdate = new Date().toLocaleTimeString();
      stale.hidden = true;
      panel.disabled = false;
    };
    socket.onclose = () => {
      panel.disabled = true;
      stale.textContent = "Connection lost. Reconnecting… " +
        (lastUpdate ? "Last update " + lastUpdate : "Waiting for the first update.");
      stale.hidden = false;
      setTimeout(open, 750);
    };
  }
  open();
}
