"use strict";
const { cases, token, profiles } = JSON.parse(
  document.getElementById("data").textContent,
);
const el = (id) => document.getElementById(id);
function text(tag, value = "", cls = "") {
  const n = document.createElement(tag);
  n.className = cls;
  n.textContent = value;
  return n;
}
const order = ["failed", "conflicting", "unknown", "supported"];
let index = 0,
  role = "candidate",
  selected = null;
const payload = () => cases[index].payload;
const summary = () => payload().result[role];
const keys = {
  delay_max: "Propagation delay",
  sck_high_min: "SCK high time",
  sck_low_min: "SCK low time",
  ioff_max: "Off-state leakage",
  iih_max: "High input leakage",
  iil_max: "Low input leakage",
  vdd_min: "Minimum supply",
  vdd_max: "Maximum supply",
  temp_min: "Minimum temperature",
  temp_max: "Maximum temperature",
  icc_max: "Supply current",
  input_max: "Input peak",
  vih: "Input high",
  vil: "Input low",
  voh: "Output high",
  vol: "Output low",
  height_max: "Package height",
  pins: "Pad functions",
  drive: "Drive topology",
  boot: "Reset behavior",
  startup_max: "Startup time",
  rate_max: "Clock rate",
  off_input_max: "Off-state input",
  off_state: "Unpowered behavior",
  cl_max: "Load capacitance",
  ioh_test: "High output load",
  iol_test: "Low output load",
  inventory: "Review coverage",
  stretch: "Clock stretching",
  ab_max: "A to B delay",
  ba_max: "B to A delay",
  b_vilc: "B-side contention",
  b_accelerator: "B-side accelerator",
  ban: "Document restriction",
  reset_min: "Reset interval",
};
function label(key) {
  const pulse = /^(t[01][hl])_(min|max)$/.exec(key);
  if (pulse)
    return (
      pulse[1].toUpperCase() +
      " " +
      (pulse[2] === "min" ? "minimum" : "maximum")
    );
  return (
    keys[key] || key.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase())
  );
}
function display(r) {
  if (!("margin" in r)) return "—";
  return (
    (r.margin === "0" || r.margin.startsWith("-") ? "" : "+") +
    r.margin.replace("-", "−") +
    " " +
    r.unit
  );
}
function badge(status) {
  return text("span", status, "badge " + status);
}
function button(caption, active, fn, cls = "") {
  const b = text("button", caption, cls);
  b.setAttribute("aria-pressed", String(active));
  b.onclick = fn;
  return b;
}
function selectCase(i) {
  index = i;
  el("search").value = "";
  role = "candidate";
  el("filter").value = "";
  render();
  window.scrollTo(0, 0);
}
function revision(p) {
  const docs = p.case.documents;
  const errata = docs.filter(
    (d) => d.kind === "erratum" && d.applies.includes(p.case.candidate),
  );
  return errata.length
    ? errata.map((d) => d.id).join(", ")
    : docs.find((d) => d.applies.includes(p.case.candidate))?.revision ||
        "No sheet";
}
function render() {
  const p = payload(),
    s = summary(),
    r = s.limiting;
  el("cases").replaceChildren();
  el("picker").replaceChildren();
  cases.forEach(({ payload: a }, i) => {
    const title = a.case.title || a.case.id;
    const desc = [a.result.ref, revision(a), a.result.candidate.status].join(
      " · ",
    );
    const opt = button(title, i === index, () => selectCase(i), "case");
    opt.append(text("small", desc));
    el("cases").append(opt);
    el("picker").add(new Option(title + " · " + desc, i, false, i === index));
  });
  el("title").textContent =
    (p.case.title || p.case.id) + " · " + (p.result.ref || "No reference");
  el("scope").textContent = [
    p.case.board.footprint || "Footprint missing",
    revision(p),
    p.case.candidate.startsWith("DEMO-")
      ? "Fictional test specification"
      : "Declared board conditions",
  ].join("  /  ");
  el("parts").replaceChildren();
  for (const k of ["candidate", "incumbent"]) {
    const tab = button(
      (k === "candidate" ? "Replacement" : "Installed") +
        " · " +
        p.result[k].part,
      k === role,
      () => {
        role = k;
        el("filter").value = "";
        render();
      },
    );
    tab.append(badge(p.result[k].status));
    el("parts").append(tab);
  }
  const block = text("div");
  block.append(text("h2", label(r.key) + "  ·  " + r.mode));
  const outcome =
    s.status === "supported"
      ? "Documented fit"
      : s.status === "failed"
        ? "Fails requirement"
        : "Review needed";
  block.append(
    text("strong", "margin" in r ? display(r) : outcome, "number " + s.status),
  );
  block.append(text("p", s.change.replaceAll("_", " ")));
  block.append(
    text(
      "div",
      order.map((st) => s.counts[st] + " " + st).join("   ·   "),
      "sub",
    ),
  );
  const coverage = s.requirements.find(
    (q) => q.key === "inventory" && q.detail.includes("stale coverage"),
  );
  if (token && coverage) {
    const action = text("button", "Review scope", "reviewScope");
    action.onclick = () => openReview(false);
    block.append(action);
  }
  el("headline").replaceChildren(block, graph(r));
  const alternatives = cases
    .map((item, i) => ({ p: item.payload, i }))
    .filter(
      (x) =>
        x.i !== index &&
        x.p.case.id === p.case.id &&
        x.p.result[role].part === s.part,
    );
  const compare = el("compare");
  compare.replaceChildren();
  compare.hidden = !alternatives.length;
  if (!compare.hidden) {
    compare.append(text("span", "Other reviews", "subhead"));
    for (const alt of alternatives.slice(0, 4)) {
      const previous = alt.p.result[role];
      const same = previous.requirements.find(
        (x) => x.key === r.key && x.mode === r.mode,
      );
      const detail =
        same && "margin" in same
          ? label(r.key) + " " + display(same)
          : previous.status;
      const desc =
        (alt.p.case.title || alt.p.case.id) +
        " · " +
        revision(alt.p) +
        " · " +
        detail +
        " ↗";
      const view = button(
        desc,
        false,
        () => {
          const selectedRole = role;
          selectCase(alt.i);
          if (selectedRole !== "candidate") {
            role = selectedRole;
            render();
          }
        },
        "link",
      );
      view.removeAttribute("aria-pressed");
      compare.append(view);
    }
  }
  selected = s.requirements.find(
    (x) =>
      x.key === r.key &&
      x.mode === r.mode &&
      x.status === r.status &&
      x.detail === r.detail,
  );
  list();
  el("rows").scrollTop = 0;
}
function graph(r) {
  const m = /^([0-9.]+) ([A-Za-z]+) [≥>] ([0-9.]+) ([A-Za-z]+)$/.exec(r.detail);
  if (
    !m ||
    m[1].includes("..") ||
    m[3].includes("..") ||
    !(Math.max(+m[1], +m[3]) > 0)
  ) {
    const d = text("div", "", "signal");
    d.append(
      text("div", "Limiting evidence", "subhead"),
      text("strong", r.detail),
      text("span", r.refs.join(" · ") || "No applicable cell", "sub"),
    );
    return d;
  }
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 358 132");
  svg.setAttribute("class", "trace");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", r.detail);
  function mark(tag, attrs, value) {
    const n = document.createElementNS(svg.namespaceURI, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (value) n.textContent = value;
    svg.append(n);
  }
  const scale = 300 / Math.max(+m[1], +m[3]),
    a = 20 + scale * m[1],
    b = 20 + scale * m[3];
  const names =
    r.key === "delay_max"
      ? ["Available time", "Worst delay"]
      : ["Available", "Required"];
  mark("rect", {
    x: Math.min(a, b),
    y: 29,
    width: Math.abs(a - b),
    height: 83,
    class: a < b ? "excess" : "safe",
  });
  [a, b].forEach((end, i) => {
    const y = 16 + i * 65;
    mark("text", { x: 10, y }, names[i]);
    mark(
      "text",
      { x: 348, y, "text-anchor": "end", class: "ink" },
      m[1 + i * 2] + " " + m[2],
    );
    mark("path", {
      d:
        "M10 " +
        (y + 31) +
        " H20 V" +
        (y + 12) +
        " H" +
        end +
        " V" +
        (y + 31) +
        " H348",
      class: i && a < b ? "event" : "",
    });
  });
  mark("path", { class: "guide", d: "M" + a + " 26 V119 M" + b + " 26 V119" });
  return svg;
}
function list() {
  const f = el("filter").value,
    all = summary().requirements;
  const rows = all.filter(
    (r) => !f || (f === "open" ? r.status !== "supported" : r.status === f),
  );
  const needle = el("search").value.trim().toLowerCase();
  if (needle)
    for (let i = rows.length - 1; i >= 0; i--) {
      const r = rows[i];
      if (
        ![label(r.key), r.key, r.field, r.mode, r.area, r.detail, ...r.refs]
          .join(" ")
          .toLowerCase()
          .includes(needle)
      )
        rows.splice(i, 1);
    }
  rows.sort((a, b) => order.indexOf(a.status) - order.indexOf(b.status));
  const limit = summary().limiting;
  const first = rows.findIndex(
    (r) =>
      r.key === limit.key && r.mode === limit.mode && r.detail === limit.detail,
  );
  if (first > 0) rows.unshift(...rows.splice(first, 1));
  if (!rows.includes(selected)) selected = rows[0];
  el("total").textContent =
    rows.length === all.length ? all.length : rows.length + " / " + all.length;
  el("rows").replaceChildren();
  if (!rows.length)
    el("rows").append(text("p", "No matching requirements", "empty"));
  for (const r of rows) {
    const b = button(
      "",
      selected === r,
      () => {
        selected = r;
        for (const a of el("rows").children)
          a.setAttribute("aria-pressed", String(a === b));
        evidence();
        if (window.innerWidth < 691)
          el("evidence").scrollIntoView({ block: "start" });
      },
      "row",
    );
    const title = text("span", label(r.key));
    title.append(text("small", r.area + " · " + r.mode));
    const flag = text("span");
    flag.append(badge(r.status));
    b.append(
      title,
      text(
        "span",
        display(r),
        "value" + (r.status === "failed" ? " failed" : ""),
      ),
      flag,
    );
    el("rows").append(b);
  }
  evidence();
}
function evidence() {
  const c = el("evidence");
  c.replaceChildren();
  c.scrollTop = 0;
  if (!selected) {
    c.append(
      text("h2", "Evidence"),
      text("p", "Select a different filter to inspect a source."),
    );
    return;
  }
  const r = selected;
  const top = text("div", "", "section-head");
  top.append(text("h2", label(r.key)), badge(r.status));
  c.append(top);
  c.append(text("p", r.detail, "value"));
  if (r.field && r.board_value)
    c.append(
      text(
        "p",
        "Board · " + r.field.replaceAll("_", " ") + " · " + r.board_value,
        "sub",
      ),
    );
  if (r.key === "pins") showPads(c, payload().case.board);
  if (r.key === "inventory") {
    const review = payload().case.reviews?.[summary().part];
    if (review)
      c.append(
        text("p", "Reviewed by " + review.by + " · " + review.reason, "sub"),
      );
  }
  if (r.corner && Object.keys(r.corner).length)
    c.append(
      text(
        "p",
        Object.entries(r.corner)
          .map(([k, v]) => k + " " + v)
          .join(" · "),
        "sub",
      ),
    );
  if (r.boundary && r.key !== summary().limiting.key)
    c.append(
      text("p", "Local boundary · " + r.boundary.replaceAll("_", " "), "sub"),
    );
  if (!r.refs.length)
    c.append(
      text(
        "p",
        "No device cell selected. Check the input contract and source coverage.",
        "sub",
      ),
    );
  const references = [...r.refs];
  for (const ref of references) {
    const [id, num] = ref.split("#"),
      doc = payload().case.documents.find((d) => d.id === id);
    if (!doc) continue;
    const evidence = doc.rows?.[Number(num) - 1],
      loc = evidence?.cite;
    const box = text("div", "", "cell");
    box.append(
      text("h3", ref + "  ·  " + (doc.revision || "Revision missing")),
    );
    box.append(
      text(
        "small",
        [doc.date || "Date missing", loc ? "p. " + loc.page : doc.kind].join(
          "  /  ",
        ),
      ),
    );
    if (!r.refs.includes(ref))
      box.append(text("small", "Superseded · historical cell"));
    if (doc.sha256) {
      const proof = text("details");
      proof.append(text("summary", "File SHA-256"), text("code", doc.sha256));
      box.append(proof);
    }
    if (loc) {
      const dl = text("dl");
      function add(k, v) {
        dl.append(text("dt", k), text("dd", v));
      }
      if (loc.pdf_page && loc.pdf_page !== loc.page)
        add("PDF page", loc.pdf_page);
      add("Table", loc.table);
      add("Row", loc.row);
      add("Column", loc.column);
      add(
        "Value",
        typeof evidence.value === "object"
          ? JSON.stringify(evidence.value)
          : String(evidence.value),
      );
      add("Header", loc.header);
      add("Notes", loc.notes.join(" · ") || "None listed");
      if (evidence.when) add("Applies", JSON.stringify(evidence.when));
      if (evidence.replaces) {
        add("Replaces", evidence.replaces);
        if (!references.includes(evidence.replaces))
          references.push(evidence.replaces);
      }
      box.append(dl);
    }
    if (typeof doc.source === "string" && doc.source.startsWith("https://")) {
      const anchor = text("a", "Open source ↗");
      anchor.href =
        doc.source + (loc ? "#page=" + (loc.pdf_page || loc.page) : "");
      anchor.rel = "noopener noreferrer";
      anchor.target = "_blank";
      const line = text("p");
      line.append(anchor);
      box.append(line);
    }
    c.append(box);
  }
}
function save(name, data) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2) + "\n"], {
      type: "application/json",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
function showPads(host, board) {
  const table = text("table", "", "pads");
  const header = text("tr");
  for (const t of ["Pin", "Role", "Net", "Peers"]) header.append(text("th", t));
  table.append(header);
  for (const [k, point] of Object.entries(board.connections || {})) {
    const tr = text("tr");
    for (const v of [k, point?.role, point?.net, point?.peers?.join?.(", ")])
      tr.append(text("td", v || "—"));
    table.append(tr);
  }
  host.append(table);
}
let view = "raw",
  draft;
function viewInputs(next) {
  try {
    if (view !== "raw") commitView();
    const parsed = JSON.parse(el("json").value);
    draft = parsed.payload?.case || parsed;
    if (!draft.board && next !== "raw")
      throw new Error("Enter a case before selecting an input view");
    const form = el("form");
    form.replaceChildren();
    function section(title, fields) {
      form.append(text("h3", title));
      for (const [k, v] of Object.entries(fields || {})) {
        const line = text("label", "", "entry");
        line.append(text("span", k.replaceAll("_", " ")));
        const input = text("input");
        const unit = profiles[draft.board.profile]?.[k];
        input.placeholder = unit ? "Required · " + unit : "Required";
        input.value =
          v === null ? "" : typeof v === "string" ? v : JSON.stringify(v);
        input.readOnly = !token || !!parsed.payload;
        input.setAttribute("aria-label", title + " · " + k);
        input.commitInput = () => {
          if (input.readOnly) return;
          const raw = input.value.trim();
          if (!raw) fields[k] = null;
          else if (v === null)
            fields[k] =
              /^(true|false|-?(0|[1-9]\d*))$/.test(raw) || raw.startsWith("{")
                ? JSON.parse(raw)
                : raw;
          else fields[k] = typeof v === "string" ? raw : JSON.parse(raw);
        };
        line.append(input);
        form.append(line);
      }
    }
    if (next === "conditions") {
      (draft.board.modes || []).forEach((m) => section(m.name, m));
      section("Fixed inputs", draft.board.fixed);
    }
    if (next === "firmware") section("Firmware", draft.board.firmware);
    if (next === "connections") showPads(form, draft.board);
    view = next;
    el("json").hidden = view !== "raw";
    form.hidden = view === "raw";
    for (const b of el("views").children)
      b.setAttribute("aria-pressed", String(b.dataset.view === view));
    el("error").textContent = "";
    form.scrollTop = 0;
  } catch (e) {
    el("error").textContent = e.message;
  }
}
function commitView() {
  if (
    view === "raw" ||
    view === "connections" ||
    !token ||
    JSON.parse(el("json").value).payload
  )
    return;
  for (const field of el("form").querySelectorAll("input")) field.commitInput();
  el("json").value = JSON.stringify(draft, null, 2);
}
for (const button of el("views").children)
  button.onclick = () => viewInputs(button.dataset.view);
el("search").oninput = () => {
  selected = null;
  list();
};
function edit(value) {
  view = "raw";
  el("form").hidden = true;
  el("json").hidden = false;
  for (const button of el("views").children)
    button.setAttribute("aria-pressed", String(button.dataset.view === "raw"));
  el("error").textContent = "";
  el("json").value = value;
  el("json").readOnly = !token;
  el("hint").textContent = token
    ? "Edit a copy of the JSON contract. Changed evidence needs a new review. Export to keep the result after closing this tab."
    : "To edit and recompute, open the saved case with spectrace app.";
  el("modal").showModal();
}
el("file").onchange = async () => {
  const file = el("file").files[0];
  if (file) edit(await file.text());
  el("file").value = "";
};
el("import").onclick = () => el("file").click();
el("edit").onclick = () => edit(JSON.stringify(payload().case, null, 2));
el("close").onclick = () => el("modal").close();
el("compute").onclick = async () => {
  const b = el("compute");
  b.disabled = true;
  b.textContent = "Checking…";
  try {
    commitView();
    const response = await fetch("/compute", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-SpecTrace": token },
      body: el("json").value,
    });
    const bundle = await response.json();
    if (!response.ok) throw new Error(bundle.error || "Invalid case");
    cases.unshift(bundle);
    selectCase(0);
    el("modal").close();
  } catch (e) {
    el("error").textContent = e.message;
  } finally {
    b.disabled = false;
    b.textContent = "Recompute";
  }
};
el("download").onclick = () => {
  try {
    commitView();
    save("position.json", JSON.parse(el("json").value));
  } catch (e) {
    el("error").textContent = e.message;
  }
};
el("export").onclick = () =>
  save(
    "spectrace-" + cases[index].sha256.slice(0, 12) + ".replay.json",
    cases[index],
  );
el("picker").onchange = (e) => selectCase(+e.target.value);
el("filter").onchange = () => {
  selected = null;
  list();
};
el("import").hidden = el("compute").hidden = !token;
if (token) {
  el("local").textContent = "Local session";
  el("edit").textContent = "Edit inputs";
}
render();

el("newCase").hidden = !token;
const names = {
  logic: "Digital logic",
  pixel: "Addressable pixel",
  "spi-adc": "SPI data converter",
  "spi-target": "SPI target",
  i2c: "I²C peripheral",
  repeater: "I²C repeater",
};
for (const [key, title] of Object.entries(names))
  if (profiles[key]) el("newProfile").add(new Option(title, key));
el("newCase").onclick = () => {
  for (const k of ["newId", "newRef", "newIncumbent", "newCandidate"])
    el(k).value = "";
  el("newProfile").value = "logic";
  el("newError").textContent = "";
  el("newDialog").showModal();
  el("newId").focus();
};
el("cancelNew").onclick = () => el("newDialog").close();
el("createNew").onclick = async () => {
  const button = el("createNew");
  button.disabled = true;
  try {
    const data = {
      id: el("newId").value.trim(),
      ref: el("newRef").value.trim(),
      profile: el("newProfile").value,
      incumbent: el("newIncumbent").value.trim(),
      candidate: el("newCandidate").value.trim(),
    };
    if (!Object.values(data).every(Boolean))
      throw new Error("Complete all fields to identify this position");
    if (cases.some(({ payload }) => payload.case.id === data.id))
      throw new Error(
        "Choose a new position name to keep its history separate",
      );
    const response = await fetch("/new", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-SpecTrace": token },
      body: JSON.stringify(data),
    });
    const result = await response.json();
    if (!response.ok)
      throw new Error(result.error || "Could not create this position");
    cases.unshift(result);
    selectCase(0);
    el("newDialog").close();
  } catch (e) {
    el("newError").textContent = e.message;
  } finally {
    button.disabled = false;
  }
};
const fileTypes = {
  evidence: [
    ".json",
    "Evidence JSON",
    "Use a staged or reviewed document. A matching reviewed file completes a pending entry.",
  ],
  source: [
    ".pdf,.txt",
    "PDF or text",
    "Stage a dated source. The app saves the extracted pages as a private JSON download for local review. A PDF requires the optional PDF tools.",
  ],
  connections: [
    ".kicad_pcb,.xml,.csv",
    "KiCad PCB, XML netlist or CSV",
    "Replace the footprint, pad map and connections. Check missing pin roles in Edit inputs.",
  ],
  conditions: [
    ".json",
    "Conditions JSON",
    "Replace all fixed values and operating modes with a file containing fixed and modes.",
  ],
  firmware: [
    ".json",
    "Firmware JSON",
    "Replace the complete firmware requirements object, including protocol and timing.",
  ],
  pio: [
    ".pio",
    "WS2812 PIO file",
    "Derive four pulse widths from the supported Pico loop and the declared bit rate. Other firmware requirements stay unchanged.",
  ],
};
function sourceFields() {
  const kind = el("fileKind").value;
  const [ext, label, help] = fileTypes[kind];
  el("sourceHelp").textContent = help;
  el("fileLabel").textContent = label;
  el("docFile").accept = ext;
  el("docFile").value = "";
  el("docMeta").hidden = kind !== "source";
  el("refField").hidden = kind !== "connections";
  el("rateField").hidden = kind !== "pio";
  el("applyReview").textContent =
    kind === "source" ? "Stage and download" : "Add and recheck";
  el("reviewError").textContent = "";
}
el("fileKind").onchange = sourceFields;
function encodedFile(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("Could not read the file"));
    reader.onload = () => resolve(reader.result.split(",")[1]);
    reader.readAsDataURL(file);
  });
}
let attaching = false;
function openReview(add) {
  attaching = add;
  el("signature").hidden = add;
  el("newDoc").hidden = !add;
  el("reviewTitle").textContent = add ? "Add evidence" : "Review coverage";
  el("reviewTarget").textContent = add ? payload().case.title : summary().part;
  el("applyReview").textContent = add ? "Add and recheck" : "Record review";
  if (add) {
    el("fileKind").value = "evidence";
    el("importRef").value = payload().case.board.ref || "";
    el("importRate").value = payload().case.board.firmware?.rate || "";
    el("docId").value = el("docRev").value = el("docDate").value = "";
    el("docTarget").value = role;
    el("docKind").value = "datasheet";
    sourceFields();
  }
  el("reviewError").textContent = "";
  el("reviewer").value = "";
  el("reason").value = "";
  el("confirmed").checked = false;
  const docs = el("docs");
  docs.replaceChildren();
  for (const d of payload().case.documents) {
    if (
      !add &&
      !d.applies.some((x) => [summary().part, "@board", "*"].includes(x))
    )
      continue;
    const item = text("details");
    item.append(
      text("summary", [d.id, d.revision, d.date, d.status].join(" · ")),
      text("pre", JSON.stringify(d, null, 2)),
    );
    docs.append(item);
  }
  el("reviewDialog").showModal();
}
el("addDoc").hidden = !token;
el("addDoc").onclick = () => openReview(true);
el("cancelReview").onclick = () => el("reviewDialog").close();
el("applyReview").onclick = async () => {
  const submit = el("applyReview");
  submit.disabled = true;
  try {
    const data = { snapshot: cases[index] };
    let endpoint = attaching ? "/attach" : "/attest";
    if (attaching) {
      const file = el("docFile").files[0];
      if (!file) throw new Error("Choose a local file");
      if (file.size > 5000000)
        throw new Error("Use the command line for files larger than 5 MB");
      const kind = el("fileKind").value;
      if (kind === "evidence") data.document = await file.text();
      else {
        endpoint = "/import";
        data.form = {
          format: kind,
          suffix: file.name.slice(file.name.lastIndexOf(".")).toLowerCase(),
          ref: el("importRef").value.trim(),
          rate: el("importRate").value.trim(),
          id: el("docId").value.trim(),
          revision: el("docRev").value.trim(),
          date: el("docDate").value.trim(),
          kind: el("docKind").value,
          applies: el("docTarget").value,
        };
        data.content = await encodedFile(file);
      }
    } else {
      Object.assign(data, {
        role,
        checked: el("confirmed").checked,
        reviewer: el("reviewer").value,
        reason: el("reason").value,
      });
    }
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-SpecTrace": token },
      body: JSON.stringify(data),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Review failed");
    if (endpoint === "/import" && result.staged)
      save(
        "staged-" + result.staged.document.sha256.slice(0, 12) + ".json",
        result.staged,
      );
    cases.unshift(endpoint === "/import" ? result.snapshot : result);
    const restoreRole = role;
    selectCase(0);
    if (restoreRole !== "candidate") {
      role = restoreRole;
      render();
    }
    el("reviewDialog").close();
  } catch (e) {
    el("reviewError").textContent = e.message;
  } finally {
    submit.disabled = false;
  }
};
