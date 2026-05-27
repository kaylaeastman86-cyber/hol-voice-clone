async function refreshVoices() {
  const res = await fetch("/api/voices");
  const voices = await res.json();
  const list = document.getElementById("voices-list");
  const select = document.getElementById("voice-select");
  list.innerHTML = "";
  select.innerHTML = "";
  if (!voices.length) {
    list.innerHTML = "<li class='empty'><em>No voices yet. Add one above.</em></li>";
    const opt = document.createElement("option");
    opt.disabled = true;
    opt.selected = true;
    opt.textContent = "(add a voice first)";
    select.appendChild(opt);
    return;
  }
  for (const v of voices) {
    const li = document.createElement("li");
    const name = document.createElement("strong");
    name.textContent = v.name;
    const code = document.createElement("code");
    code.textContent = v.id;
    const del = document.createElement("button");
    del.textContent = "Delete";
    del.dataset.id = v.id;
    del.dataset.name = v.name;
    li.append(name, code, del);
    list.appendChild(li);

    const opt = document.createElement("option");
    opt.value = v.id;
    opt.textContent = v.name;
    select.appendChild(opt);
  }
  list.querySelectorAll("button[data-id]").forEach(b => {
    b.onclick = async () => {
      if (!confirm(`Delete voice "${b.dataset.name}"?`)) return;
      await fetch(`/api/voices/${b.dataset.id}`, { method: "DELETE" });
      refreshVoices();
    };
  });
}

document.getElementById("add-voice-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = e.target.querySelector("button[type=submit]");
  btn.disabled = true;
  btn.textContent = "Uploading...";
  try {
    const res = await fetch("/api/voices", { method: "POST", body: new FormData(e.target) });
    if (!res.ok) throw new Error(await res.text());
    e.target.reset();
    await refreshVoices();
  } catch (err) {
    alert(`Add voice failed: ${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = "Add voice";
  }
});

document.getElementById("synth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const result = document.getElementById("result");
  const status = document.getElementById("status");
  const btn = document.getElementById("generate-btn");
  result.innerHTML = "";
  status.classList.remove("hidden");
  status.textContent = "Generating... (first run loads the XTTS model, ~30-60s)";
  btn.disabled = true;
  try {
    const form = new FormData();
    form.append("voice_id", document.getElementById("voice-select").value);
    form.append("text", document.getElementById("text").value);
    const video = document.getElementById("video").files[0];
    if (video) form.append("video", video);
    const res = await fetch("/api/synthesize", { method: "POST", body: form });
    if (!res.ok) throw new Error(await res.text());
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const isVideo = blob.type.startsWith("video");
    const disp = res.headers.get("content-disposition") || "";
    const filename = (disp.match(/filename="?([^"]+)"?/) || [])[1]
                  || (isVideo ? "output.mp4" : "output.wav");
    const player = isVideo
      ? `<video controls src="${url}"></video>`
      : `<audio controls src="${url}"></audio>`;
    result.innerHTML = `
      ${player}
      <p><a class="download" href="${url}" download="${filename}">Download ${filename}</a></p>
    `;
    status.textContent = "Done.";
  } catch (err) {
    status.textContent = "";
    result.innerHTML = `<p class="error">Error: ${err.message}</p>`;
  } finally {
    btn.disabled = false;
  }
});

refreshVoices();
