const el = id => document.getElementById(id);

function addSection(section = {}) {
  const row = document.createElement("div");
  row.className = "section-row";
  row.innerHTML = `
    <label>Section name<input class="section-name" required></label>
    <label>Length (mm)<input type="number" min="1" step="1" required></label>
    <button type="button">Up</button><button type="button">Down</button>
    <button type="button">Remove</button>`;
  row.querySelector(".section-name").value = section.name ?? "";
  row.querySelector("input[type=number]").value = section.length_mm ?? "";
  const [up, down, remove] = row.querySelectorAll("button");
  up.onclick = () => row.previousElementSibling?.before(row);
  down.onclick = () => row.nextElementSibling?.after(row);
  remove.onclick = () => row.remove();
  el("sections").append(row);
}

export function layoutEditor(state, request) {
  let revision;
  function show(visible) {
    el("layout").hidden = !visible;
    el("railway").hidden = visible || !state().world;
    el("welcome").hidden = visible || !!state().world;
    el("error").hidden = true;
  }
  function open() {
    const {world} = state();
    revision = state().revision;
    el("world-name").value = world?.name ?? "";
    el("kind").value = world?.topology ?? "open_line";
    el("sections").replaceChildren();
    (world?.sections ?? [{}]).forEach(addSection);
    show(true);
    el("world-name").focus();
  }
  el("new").onclick = open;
  el("edit").onclick = open;
  el("add-section").onclick = () => addSection();
  el("cancel-layout").onclick = () => show(false);
  el("layout").onsubmit = async event => {
    event.preventDefault();
    const sections = [...el("sections").children].map(row => ({
      name: row.querySelector(".section-name").value,
      length_mm: row.querySelector("input[type=number]").valueAsNumber
    }));
    if (await request("layout", {
      revision, sections, name: el("world-name").value, topology: el("kind").value
    })) show(false);
  };
}
