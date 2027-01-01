const el = id => document.getElementById(id);

function add(train = {}) {
  const row = document.createElement("div");
  row.className = "train-row";
  row.innerHTML = `
    <label>Train name<input required></label>
    <label>Length (mm)<input type="number" min="1" step="1" required></label>
    <button type="button">Remove</button>`;
  const [name, length] = row.querySelectorAll("input");
  name.value = train.name ?? "";
  length.value = train.length_mm ?? "";
  row.querySelector("button").onclick = () => row.remove();
  el("trains").append(row);
}

export function rosterEditor(state, request) {
  let revision;
  function show(visible) {
    el("roster").hidden = !visible;
    el("railway").hidden = visible;
    el("error").hidden = true;
  }
  el("edit-roster").onclick = () => {
    revision = state().revision;
    el("trains").replaceChildren();
    state().world.trains.forEach(add);
    show(true);
  };
  el("add-train").onclick = () => add();
  el("cancel-roster").onclick = () => show(false);
  el("roster").onsubmit = async event => {
    event.preventDefault();
    const trains = [...el("trains").children].map(row => {
      const [name, length] = row.querySelectorAll("input");
      return {name: name.value, length_mm: length.valueAsNumber};
    });
    if (await request("roster", {revision, trains})) show(false);
  };
}
