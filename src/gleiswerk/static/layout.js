const el = id => document.getElementById(id);

function addSection(section = {}) {
  const row = document.createElement("div");
  row.className = "section-row";
  row.innerHTML = `
    <label>Section name<input class="section-name" required></label>
    <label>Length (mm)<input type="number" min="1" step="1" required></label>
    <label>Module<input class="module" type="number" min="1" step="1"></label>
    <label>Input<input class="input" type="number" min="1" max="16" step="1"></label>
    <button type="button">Up</button><button type="button">Down</button>
    <button type="button">Remove</button>`;
  row.querySelector(".section-name").value = section.name ?? "";
  row.querySelector("input[type=number]").value = section.length_mm ?? "";
  row.querySelector(".module").value = section.s88?.module ?? "";
  row.querySelector(".input").value = section.s88?.input ?? "";
  const [up, down, remove] = row.querySelectorAll("button");
  up.onclick = () => row.previousElementSibling?.before(row);
  down.onclick = () => row.nextElementSibling?.after(row);
  remove.onclick = () => row.remove();
  el("sections").append(row);
}

export function layoutEditor(state, request) {
  let revision, creating;
  function show(visible) {
    el("layout").hidden = !visible;
    el("railway").hidden = visible || !state().world;
    el("welcome").hidden = visible || !!state().world;
    el("error").hidden = true;
  }
  function open(blank) {
    creating = blank;
    const world = blank ? null : state().world;
    revision = blank ? null : state().revision;
    el("ip").value = world?.cs3_ip ?? "";
    el("world-name").value = world?.name ?? "";
    el("kind").value = world?.topology ?? "open_line";
    el("sections").replaceChildren();
    (world?.sections ?? [{}]).forEach(addSection);
    show(true);
    el("world-name").focus();
  }
  el("new").onclick = el("new-world").onclick = () => open(true);
  el("edit").onclick = () => open(false);
  el("add-section").onclick = () => addSection();
  el("cancel-layout").onclick = () => show(false);
  el("layout").onsubmit = async event => {
    event.preventDefault();
    const sections = [...el("sections").children].map(row => ({
      s88: wiring(row),
      name: row.querySelector(".section-name").value,
      length_mm: row.querySelector("input[type=number]").valueAsNumber
    }));
    if (await request(creating ? "switch/new" : "layout", {
      revision, sections, cs3_ip: el("ip").value || null, name: el("world-name").value, topology: el("kind").value
    })) show(false);
  };
}

function wiring(row) {
  const module = row.querySelector(".module");
  const input = row.querySelector(".input");
  if (!module.value && !input.value) return null;
  return {module: module.valueAsNumber, input: input.valueAsNumber};
}
