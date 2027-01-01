import {rosterEditor} from "./roster.js";
import {layoutEditor} from "./layout.js";
import {connect} from "./connection.js";
import {showEvents} from './events.js';
const byId = id => document.getElementById(id);
let current;

function sectionView(section, index) {
  const tile = document.createElement("button");
  tile.className = "section";
  tile.innerHTML = "<b></b><span></span><i class='rails'></i><span class='reading'></span><span class='fit'></span>";
  tile.children[0].textContent = section.name;
  tile.children[1].textContent = section.length_mm + " mm";
  tile.onclick = () => request("toggle/" + index);
  return tile;
}

function render(state) {
  const {world, mode, readings} = state;
  const previous = current;
  current = state;
  byId("welcome").hidden = !!world;
  byId("railway").hidden = !world;
  if (!world) return;
  if (JSON.stringify(previous?.world) !== JSON.stringify(world)) {
    byId("topology").textContent = world.topology === "closed_loop" ? "Closed loop" : "Open line";
    byId("name").textContent = world.name;
    byId("track").replaceChildren(...world.sections.map(sectionView));
    byId("train").replaceChildren(
      new Option("Select a train", ""),
      ...world.trains.map(train => new Option(train.name, train.name))
    );
  }
  byId("filename").textContent = state.filename || "No file selected";
  byId("dirty").hidden = !state.dirty;
  byId("missing").textContent = state.missing.length ?
    "Missing connections · " + state.missing.join(", ") : "All connections configured · Hardware unverified";
  byId("warning").hidden = !state.warning;
  byId("warning").textContent = state.warning;
  byId("tracking").textContent = state.assigned
    ? "Tracking " + state.assigned + " · " + state.location.join(" + ")
    : state.warning ? "" : "No train assigned";
  byId("clear").hidden = !state.assigned;
  updateConfirmation();
  const running = mode === "Simulation";
  byId("edit-roster").disabled = mode !== "Disconnected";
  byId("edit").disabled = mode !== "Disconnected";
  byId("history").hidden = !running;
  showEvents(state.events);
  byId("mode").textContent = mode;
  byId("simulation").textContent = running ? "Stop simulation" : "Start simulation";
  readings.forEach((value, index) => {
    const tile = byId("track").children[index];
    tile.disabled = !running;
    tile.classList.toggle("occupied", value === true);
    tile.querySelector(".reading").textContent =
      value === null ? "Unknown occupancy" : value ? (state.assigned || "Occupied by an unknown train") : "Free";
  });
}

async function request(path, data) {
  try {
    const response = await fetch("/api/" + path, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(data)
    });
    if (!response.ok) {
      const {detail} = await response.json();
      throw new Error(Array.isArray(detail) ?
        detail.map(problem => problem.loc.join(".") + " " + problem.msg).join("; ") : detail);
    }
    byId("error").hidden = true;
    return true;
  } catch (error) {
    byId("error").textContent = error.message;
    byId("error").hidden = false;
    return false;
  }
}

byId("example").onclick = () => request("example");
byId("simulation").onclick = () =>
  request("simulation/" + (current.mode === "Simulation" ? "stop" : "start"));
connect(render);

function updateConfirmation() {
  const fit = current.fits[byId("train").selectedIndex - 1];
  byId("advice").hidden = !fit;
  document.querySelectorAll(".fit").forEach((label, index) => {
    label.textContent = fit ? (fit[index] > 0 ? "+" : "") + fit[index] + " mm" : "";
  });
  byId("confirm").disabled = !current.can_confirm || !byId("train").value;
}

byId("train").onchange = updateConfirmation;
byId("clear").onclick = () => request("clear");
byId("confirm").onclick = () => request("confirm", {
  train: byId("train").value,
  revision: current.revision,
  readings: current.readings
});

byId("clear-log").onclick = () => request("events/clear");

layoutEditor(() => current, request);

rosterEditor(() => current, request);

byId("save").onclick = () => request("save");
byId("save-as").onclick = () => request("save?as_copy=true");
