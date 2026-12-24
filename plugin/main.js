const { Plugin, TFile } = require("obsidian");

// action: [priority, [frame, ms], ...]. A running action is only interrupted by one of equal or higher priority.
const ACTS = {
  hello:    [3, ["raise", 900], ["toast", 1200], ["smile", 400]],
  open:     [1, ["stand", 1300]],
  type:     [1, ["chin", 4000]],
  palette:  [2, ["offer", 1800]],
  search:   [2, ["swirl", 1600]],
  settings: [2, ["fluster", 1300]],
  save:     [2, ["wink", 450], ["bang", 900]],
  copy:     [2, ["pinch", 1100]],
  paste:    [2, ["wink", 1000]],
  undo:     [2, ["wince", 1100]],
  create:   [3, ["raise", 700], ["laugh", 1200]],
  rename:   [3, ["laugh", 1300]],
  remove:   [3, ["shock", 550], ["reel", 260], ["fall", 260], ["legs1", 420], ["legs2", 420], ["legs1", 420], ["legs2", 420], ["swirl", 1000]],
  done:     [4, ["drink", 1100], ["toast", 1300]],
  undone:   [4, ["queasy", 900], ["hold", 1200]],
  allDone:  [5, ["drink", 900], ["raise", 500], ["laugh", 500], ["raise", 500], ["laugh", 500], ["raise", 1000]],
  poke:     [4, ["fluster", 700], ["laugh", 800]],
  overpoke: [5, ["hold", 700], ["spill", 2200], ["swirl", 1100]],
  sleep:    [0, ["nod1", 1600], ["nod2", 1600], ["nod1", 900], ["nod2", 1500], ["sleep", Infinity]],
  wake:     [3, ["shock", 800]],
};
// resting loop by glasses drunk today: sober, tipsy, drunk, gone
const REST = [
  [0, ["smile", 5200], ["toast", 1000]],
  [3, ["toast", 4200], ["smile", 1800]],
  [6, ["drunk", 5200], ["toast", 1200]],
  [10, ["dizzy", 4600], ["swirl", 2400]],
];
const IDLE_MS = 3 * 60 * 1000;
const today = () => window.moment().format("YYYY-MM-DD");

module.exports = class ShotTrickSkin extends Plugin {
  async onload() {
    this.data = Object.assign({ date: today(), shots: 0 }, await this.loadData());
    this.prio = -1;
    this.pokes = [];
    const url = (f) => this.app.vault.adapter.getResourcePath(`${this.manifest.dir}/${f}`);
    const names = new Set([...Object.values(ACTS), ...REST].flatMap((a) => a.slice(1).map((s) => s[0])));
    this.frames = {};
    for (const n of names) (this.frames[n] = new Image()).src = url(`frames/${n}.webp`); // preloaded, so swaps never flash

    // sounds/done.mp3, done2.mp3, ...: one is picked at random; an action without a file stays silent
    this.voice = new Audio();
    this.sounds = {};
    const { adapter } = this.app.vault;
    const dir = `${this.manifest.dir}/sounds`;
    for (const f of (await adapter.exists(dir)) ? (await adapter.list(dir)).files : []) {
      const name = f.split("/").pop().match(/^[a-z]+/i)?.[0];
      if (ACTS[name]) (this.sounds[name] ??= []).push(adapter.getResourcePath(f));
    }

    // Ultra Lobster's own glass subtheme and custom-background switch
    this.classes = ["shot-trick", "ulu-abaddon-glass-d", "ulu-enable-custom-bg"];
    document.body.addClasses(this.classes);
    const vars = { "--ulu-custom-bg-snippet": "bg.webp", "--st-soft": "bg-soft.webp", "--st-day": "bg-day.webp" };
    for (const n of ["shelf", "counter", "shelf-day", "counter-day", "glass", "props"]) vars[`--st-${n}`] = `bar/${n}.svg`;
    for (const v in vars) document.body.style.setProperty(v, `url("${url(vars[v])}")`);
    this.register(() => Object.keys(vars).forEach((v) => document.body.style.removeProperty(v)));

    this.stage = createDiv({ cls: "st-stage" });
    // the lamps are the light switch
    this.stage.createEl("button", { cls: "st-switch", attr: { "aria-label": "开灯 / 关灯（浅色 / 深色）" } }).addEventListener("click", (e) => {
      e.stopPropagation();
      this.app.commands.executeCommandById("theme:toggle-light-dark");
    });
    this.girl = this.stage.createEl("img", { cls: "st-girl", attr: { alt: "", draggable: "false" } });
    this.bar = this.stage.createDiv({ cls: "st-bar" });
    this.stage.addEventListener("click", () => this.poke());
    this.app.workspace.onLayoutReady(() => this.start());
  }

  onunload() {
    window.clearTimeout(this.timer);
    window.clearTimeout(this.idle);
    this.voice.pause();
    this.stage.remove();
    document.body.removeClasses(this.classes);
  }

  start() {
    const { workspace, vault, metadataCache } = this.app;
    this.mount();
    // Obsidian adds this stylesheet after onload; stacked tabs were measured without it
    window.setTimeout(() => workspace.iterateRootLeaves((l) => l.parent.updateSlidingTabs?.()), 500);
    this.pour(0);
    this.play("hello");
    this.active();

    this.registerEvent(workspace.on("layout-change", () => this.mount()));
    this.registerEvent(workspace.on("file-open", (f) => f && this.play("open")));
    this.registerEvent(workspace.on("editor-change", () => this.play("type")));
    this.registerEvent(workspace.on("active-leaf-change", (l) => l?.view.getViewType() === "search" && this.play("search")));
    // sync also creates files, with an old ctime
    this.registerEvent(vault.on("create", (f) => f instanceof TFile && Date.now() - f.stat.ctime < 3000 && this.play("create")));
    this.registerEvent(vault.on("rename", () => this.play("rename")));
    this.registerEvent(vault.on("delete", () => this.play("remove")));

    this.tasks = new Map();
    for (const f of vault.getMarkdownFiles()) this.tasks.set(f.path, this.count(metadataCache.getFileCache(f)));
    this.registerEvent(vault.on("rename", (f, old) => this.tasks.set(f.path, this.tasks.get(old))));
    this.registerEvent(metadataCache.on("changed", (f, _, cache) => this.tally(f.path, this.count(cache))));

    const on = (type, fn) => this.registerDomEvent(document, type, fn, { capture: true, passive: true });
    for (const t of ["keydown", "pointerdown", "wheel"]) on(t, () => this.active());
    on("copy", () => this.play("copy"));
    on("cut", () => this.play("copy"));
    on("paste", () => this.play("paste"));
    // on window: Obsidian stops the hotkeys it handles before they reach the document
    this.registerDomEvent(window, "keydown", (e) => {
      if (!(e.metaKey || e.ctrlKey)) return;
      if (e.code === "KeyS") this.play("save");
      if (e.code === "KeyZ") this.play("undo");
    }, { capture: true, passive: true });
    // settings open in their own window, so there is no modal here to watch for
    const { setting } = this.app;
    const { onOpen } = setting;
    setting.onOpen = (...a) => {
      this.play("settings");
      return onOpen.apply(setting, a);
    };
    this.register(() => (setting.onOpen = onOpen));
    const modals = new MutationObserver((ms) => {
      for (const n of ms.flatMap((m) => [...m.addedNodes])) {
        if (n.classList?.contains("modal-container") && !n.querySelector(".mod-settings")) this.play("palette");
      }
    });
    modals.observe(document.body, { childList: true });
    this.register(() => modals.disconnect());
  }

  mount() {
    const profile = this.app.workspace.leftSplit?.containerEl.querySelector(".workspace-sidedock-vault-profile");
    if (profile && this.stage.nextElementSibling !== profile) profile.before(this.stage);
  }

  play(name) {
    const [prio, ...steps] = ACTS[name];
    if (this.asleep && name !== "wake" && name !== "sleep") return; // sync at night does not wake her, you do
    if (prio < this.prio) return;
    if (name === this.act && steps.length === 1) return this.hold(steps[0][1]); // still typing: same pose, longer
    this.act = name;
    this.prio = prio;
    this.say(name);
    this.run(steps, 0, () => this.rest());
  }

  say(name) {
    const clips = this.sounds[name];
    if (!clips) return;
    this.voice.src = clips[Math.floor(Math.random() * clips.length)]; // cuts off the line before it
    this.voice.play().catch(() => {}); // unreadable file, or nothing clicked yet
  }

  rest() {
    this.act = null;
    this.prio = -1;
    if (this.asleep) return;
    const loop = REST.filter(([n]) => this.data.shots >= n).pop().slice(1);
    this.run(loop, 0, () => this.rest(), true);
  }

  run(steps, i, then, calm) {
    if (i === steps.length) return then();
    this.show(steps[i][0], calm);
    this.next = () => this.run(steps, i + 1, then, calm);
    this.hold(steps[i][1]);
  }

  hold(ms) {
    window.clearTimeout(this.timer);
    if (ms !== Infinity) this.timer = window.setTimeout(this.next, ms);
  }

  show(frame, calm) {
    if (this.frame === frame) return;
    this.frame = frame;
    this.girl.src = this.frames[frame].src;
    if (calm || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    this.girl.animate(
      [{ transform: "translateY(7px) scale(1.03, .95)" }, { transform: "translateY(-5px) scale(.985, 1.02)", offset: 0.45 }, { transform: "none" }],
      { duration: 260, easing: "cubic-bezier(.3,1.4,.5,1)" }
    );
  }

  active() {
    if (this.asleep) {
      this.asleep = false;
      this.stage.removeClass("is-asleep");
      this.prio = -1;
      this.play("wake");
    }
    window.clearTimeout(this.idle);
    this.idle = window.setTimeout(() => {
      this.prio = -1;
      this.asleep = true;
      this.stage.addClass("is-asleep"); // lights down
      this.play("sleep");
    }, IDLE_MS);
  }

  poke() {
    const now = Date.now();
    this.pokes = this.pokes.filter((t) => now - t < 3000).concat(now);
    if (this.pokes.length >= 5) {
      this.pokes = [];
      this.play("overpoke");
    } else {
      this.act = null; // every poke restarts the reaction
      this.play("poke");
    }
  }

  count(cache) {
    const t = (cache?.listItems ?? []).filter((i) => i.task !== undefined);
    return { done: t.filter((i) => i.task === "x" || i.task === "X").length, all: t.length };
  }

  tally(path, now) {
    const was = this.tasks.get(path);
    this.tasks.set(path, now);
    // a task ticked by hand moves the count by a few and leaves the list as long as it was; bulk edits do neither
    const diff = was ? now.done - was.done : 0;
    if (!diff || Math.abs(diff) > 3 || Math.abs(now.all - was.all) > 1) return;
    this.pour(diff);
    this.play(diff < 0 ? "undone" : now.done === now.all && now.all > 2 ? "allDone" : "done");
  }

  pour(n) {
    if (this.data.date !== today()) this.data = { date: today(), shots: 0 };
    this.data.shots = Math.max(0, this.data.shots + n);
    const { shots } = this.data;
    this.bar.style.setProperty("--shots", shots);
    this.bar.setAttribute("aria-label", `今天完成 ${shots} 个任务`);
    if (n) this.saveData(this.data);
  }
};
