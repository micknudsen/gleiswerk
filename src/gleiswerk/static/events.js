export function showEvents(entries) {
  const list = document.getElementById("events");
  const atEnd = list.scrollHeight - list.scrollTop - list.clientHeight < 4;
  const rows = entries.map(({number, time, category, message}) => {
    const row = document.createElement("li");
    row.value = number;
    const stamp = document.createElement("time");
    stamp.dateTime = time;
    stamp.textContent = new Date(time).toLocaleTimeString();
    const label = document.createElement("b");
    label.textContent = category;
    row.append(stamp, label, message);
    return row;
  });
  list.replaceChildren(...rows);
  if (atEnd) list.scrollTop = list.scrollHeight;
}
