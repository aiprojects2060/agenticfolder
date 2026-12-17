// The window. The program (src/) checks the name and the place and makes the folder.
(() => {
  const $ = id => document.getElementById(id), ask = __TAURI__.core.invoke, win = __TAURI__.window.getCurrentWindow();
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let agent = { name() {}, pose() {}, no() {}, look() {} }, busy = false, stop = null, full = "", asked = 0, pose = "open";
  const turn = to => { pose = to; agent.pose(to); };
  // The first start of the 3D needs a second on the graphics card. The window and the form come first.
  function start() {
    try { agent = makeAgent($("view"), false, calm); $("view").classList.add("on"); } catch { $("win").classList.add("no3d"); }
    agent.pose(pose); agent.name($("name").value);
    // the name plate needs the font, so write it again when the font is ready
    document.fonts.ready.then(() => agent.name($("name").value));
  }

  function draw() {
    const name = $("name").value.trim();
    for (const id of ["name", "place"]) $(id).setAttribute("aria-invalid", String(stop?.field === id));
    if ($("stop").textContent !== (stop?.text ?? "")) { $("stop").textContent = stop?.text ?? ""; if (stop) agent.no(); }
    $("result").hidden = !!stop || !name || !$("place").value.trim();
    $("path").textContent = full;
    $("create").disabled = busy || !!stop || !name || !$("place").value.trim();
    $("create").textContent = busy ? "Creating folder" : "Create folder";
    for (const id of ["name", "place", "choose"]) $(id).disabled = busy;
  }
  async function show() {
    const mine = ++asked;
    agent.name($("name").value);
    const answer = await ask("look", { name: $("name").value, place: $("place").value });
    if (mine !== asked || busy) return; // a newer letter has its own answer
    ({ full, stop } = answer); draw();
  }
  $("name").oninput = $("place").oninput = show;
  $("choose").onclick = async () => {
    $("choose").disabled = true;
    const place = await ask("choose", { place: $("place").value }).catch(() => null);
    $("choose").disabled = false;
    if (place) { $("place").value = place; show(); }
    $("choose").focus();
  };
  $("form").onsubmit = async e => {
    e.preventDefault(); if ($("create").disabled) return;
    asked++; busy = true; draw(); turn("busy");
    const enough = new Promise(done => setTimeout(done, 1500)); // time to see the parts get their colour
    try {
      const made = await ask("create", { name: $("name").value, place: $("place").value });
      await enough; busy = false; draw();
      $("made").textContent = made; $("form").hidden = true; $("ready").hidden = false;
      turn("done"); $("title").focus();
    } catch (error) {
      busy = false; stop = error?.text ? error : { field: "place", text: "The program stopped the work. Choose a different place." };
      turn("open"); draw(); $(stop.field).focus();
    }
  };
  $("open").onclick = async () => {
    if (await ask("open_folder")) return;
    $("title").textContent = "The folder is not there now"; // a person moved or deleted it after the program made it
    $("open").disabled = true;
  };
  $("again").onclick = () => {
    $("title").textContent = "Your folder is ready"; $("open").disabled = false;
    $("ready").hidden = true; $("form").hidden = false; $("name").value = ""; full = ""; turn("open"); show(); $("name").focus();
  };
  $("copy").onclick = async () => {
    await navigator.clipboard.writeText("Read AGENTS.md and start.");
    $("copy").textContent = "Copied"; setTimeout(() => { $("copy").textContent = "Copy"; }, 1600);
  };
  $("small").onclick = () => win.minimize();
  $("close").onclick = () => win.close();
  addEventListener("pointermove", e => agent.look(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1));
  // this is a window, not a web page: no page menu, no reload, no search, no print
  addEventListener("contextmenu", e => { if (!e.target.closest("input")) e.preventDefault(); });
  addEventListener("keydown", e => { if (/^F([1-35-9]|1\d)$/.test(e.key) || (e.ctrlKey && !e.altKey && /^[b-z]$/i.test(e.key) && !/^[cvxyz]$/i.test(e.key))) e.preventDefault(); });

  ask("documents").then(place => { $("place").value = place; show(); });
  $("name").focus();
  addEventListener("load", () => setTimeout(start, 120));
})();
