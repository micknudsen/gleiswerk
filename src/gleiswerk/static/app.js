const byId = id => document.getElementById(id);

function sectionView(section) {
  const tile = document.createElement("article");
  tile.className = "section";
  tile.innerHTML = "<b></b><span></span><i class='rails'></i><span>Unknown occupancy</span>";
  tile.children[0].textContent = section.name;
  tile.children[1].textContent = section.length_mm + " mm";
  return tile;
}

function render({world, mode}) {
  byId("welcome").hidden = !!world;
  byId("railway").hidden = !world;
  if (!world) return;
  byId("name").textContent = world.name;
  byId("mode").textContent = mode;
  byId("track").replaceChildren(...world.sections.map(sectionView));
  byId("train").replaceChildren(
    new Option("Select a train", ""),
    ...world.trains.map(train => new Option(train.name, train.name))
  );
}

async function request(path, method = "POST") {
  try {
    const response = await fetch("/api/" + path, {method});
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail);
    byId("error").hidden = true;
    render(result);
  } catch (error) {
    byId("error").textContent = error.message;
    byId("error").hidden = false;
  }
}

byId("example").onclick = () => request("example");
request("state", "GET");
