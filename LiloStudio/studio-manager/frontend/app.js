let state = {
  overview: null,
  currentEpisodeId: null,
  episodeData: null,
  bible: null,
  activeAct: 'all',
  search: '',
  currentSceneId: null,
  currentSubtab: 'takes',
};

async function api(url, opts = {}) {
  const res = await fetch(url, opts);
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || res.statusText);
  }
  return res.json();
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.remove('hidden');
  setTimeout(() => t.classList.add('hidden'), 2800);
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

async function loadOverview(selectEpId = null) {
  state.overview = await api('/api/overview');
  const sel = document.getElementById('episodeSelect');
  sel.innerHTML = state.overview.episodes.map(ep =>
    `<option value="${esc(ep.id)}">${esc(ep.id)} — ${esc(ep.title)} (${ep.approved_scenes}/${ep.total_scenes})</option>`
  ).join('');
  if (!state.currentEpisodeId || selectEpId) {
    state.currentEpisodeId = selectEpId || (state.overview.episodes[0]?.id ?? null);
  }
  sel.value = state.currentEpisodeId || '';
  if (state.currentEpisodeId) await loadEpisode(state.currentEpisodeId);
}

async function loadEpisode(epId) {
  state.currentEpisodeId = epId;
  state.episodeData = await api(`/api/episodes/${epId}`);
  renderBanner();
  renderActFilters();
  renderScenes();
  renderPostProduction();
}

async function loadBible() {
  state.bible = await api('/api/bible');
  const tmpl = state.bible.prompt_templates[0];
  document.getElementById('globalTemplateBox').textContent = tmpl ? tmpl.content : 'No global template defined.';

  document.getElementById('charactersGrid').innerHTML = state.bible.characters.map(c => `
    <div class="info-card">
      <div class="id-tag">${esc(c.id)} • v${c.version}</div>
      <h3>${esc(c.name)}</h3>
      <p>${esc(c.canonical_appearance)}</p>
      ${c.story_state_rules ? `<p><strong>State:</strong> ${esc(c.story_state_rules)}</p>` : ''}
    </div>
  `).join('');

  document.getElementById('environmentsGrid').innerHTML = state.bible.environments.map(e => `
    <div class="info-card">
      <div class="id-tag">${esc(e.id)}</div>
      <h3>${esc(e.name)}</h3>
      <p>${esc(e.description)}</p>
    </div>
  `).join('');

  document.getElementById('objectsGrid').innerHTML = state.bible.objects.map(o => `
    <div class="info-card">
      <div class="id-tag">${esc(o.id)}</div>
      <h3>${esc(o.name)}</h3>
      <p>${esc(o.story_use)}</p>
      ${o.state_rules ? `<p><strong>Rule:</strong> ${esc(o.state_rules)}</p>` : ''}
    </div>
  `).join('');

  document.getElementById('assetsGrid').innerHTML = state.bible.assets.length
    ? state.bible.assets.map(a => `
        <div class="asset-card">
          <img src="/media/${encodeURI(a.file_path)}" alt="${esc(a.label)}" />
          <div class="cap">
            <strong>${esc(a.label)}</strong><br/>
            <span class="muted">${esc(a.entity_type)} • ${esc(a.entity_id)}</span>
          </div>
        </div>
      `).join('')
    : '<p class="muted">No reference images uploaded yet. Click "+ Upload Reference Image" to add Lilo, Dragon, or World Style Bible references.</p>';
}

function renderBanner() {
  const { episode, scenes, exports: exps, shorts } = state.episodeData;
  const approved = scenes.filter(s => s.status === 'approved').length;
  const pct = scenes.length ? Math.round((approved / scenes.length) * 100) : 0;
  document.getElementById('episodeBanner').innerHTML = `
    <div>
      <span class="badge badge-${esc(episode.status)}">${esc(episode.id)} • ${esc(episode.status)}</span>
      <h2>${esc(episode.title)}</h2>
      <p>${esc(episode.premise)}</p>
    </div>
    <div class="stats-row">
      <div class="stat-box"><div class="num">${approved}/${scenes.length}</div><div class="lbl">Approved (${pct}%)</div></div>
      <div class="stat-box"><div class="num">${exps.length}</div><div class="lbl">16:9 Exports</div></div>
      <div class="stat-box"><div class="num">${shorts.length}</div><div class="lbl">9:16 Shorts</div></div>
    </div>
  `;
}

function renderActFilters() {
  const acts = state.episodeData.acts || [];
  const pills = [`<button class="pill ${state.activeAct === 'all' ? 'active' : ''}" onclick="setAct('all')">All (${state.episodeData.scenes.length})</button>`];
  for (const a of acts) {
    pills.push(`<button class="pill ${state.activeAct === a.act_number ? 'active' : ''}" onclick="setAct(${a.act_number})">Act ${a.act_number}: ${esc(a.title)} (${a.start_scene}–${a.end_scene})</button>`);
  }
  document.getElementById('actFilters').innerHTML = pills.join('');
}

function setAct(act) {
  state.activeAct = act;
  renderActFilters();
  renderScenes();
}

function renderScenes() {
  const q = state.search.toLowerCase().trim();
  const list = state.episodeData.scenes.filter(s => {
    if (state.activeAct !== 'all' && s.act_number !== state.activeAct) return false;
    if (q) {
      const hay = `${s.scene_number} ${s.title} ${s.source_description} ${s.dialogue_albanian} ${s.dialogue_english}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  document.getElementById('scenesGrid').innerHTML = list.map(s => `
    <div class="scene-card" onclick="openSceneModal('${esc(s.id)}')">
      ${s.continuity_frame_path
        ? `<img class="scene-thumb" src="/media/${encodeURI(s.continuity_frame_path)}" loading="lazy" alt="SC${s.scene_number}" />`
        : `<div class="scene-thumb-placeholder">No approved clip yet</div>`}
      <div class="scene-card-body">
        <div class="scene-meta">
          <span class="scene-num">SC${String(s.scene_number).padStart(3, '0')} • Act ${s.act_number}</span>
          <span class="badge badge-${esc(s.status)}">${esc(s.status)}</span>
        </div>
        <h3 class="scene-title">${esc(s.title)}</h3>
        <p class="scene-desc">${esc(s.dialogue_english || s.dialogue_albanian || s.source_description || s.video_prompt)}</p>
        <div class="scene-foot">
          <span>Prompt v${s.flow_prompt_version}</span>
          <span>${s.take_count} take${s.take_count === 1 ? '' : 's'}</span>
        </div>
      </div>
    </div>
  `).join('');
}

function renderPostProduction() {
  const { exports: exps, shorts, scenes } = state.episodeData;
  document.getElementById('exportsList').innerHTML = exps.length
    ? exps.map(e => `
        <div class="list-item">
          <div class="take-head">
            <strong>${esc(e.id)} (${e.scene_count} scenes • ${Math.round(e.duration_seconds)}s • ${e.lufs ?? '—'} LUFS)</strong>
            <a class="btn btn-secondary btn-sm" href="/media/${encodeURI(e.file_path)}" download>Download MP4</a>
          </div>
          <video controls preload="metadata" src="/media/${encodeURI(e.file_path)}"></video>
        </div>
      `).join('')
    : '<p class="muted">No exports yet.</p>';

  const approvedScenes = scenes.filter(s => s.status === 'approved');
  document.getElementById('shortScenePicker').innerHTML = approvedScenes.map(s => `
    <label><input type="checkbox" name="shortScene" value="${esc(s.id)}" /> SC${String(s.scene_number).padStart(2, '0')} ${esc(s.title)}</label>
  `).join('') || '<p class="muted">Approve scenes first.</p>';

  document.getElementById('shortsList').innerHTML = shorts.length
    ? shorts.map(sh => `
        <div class="list-item">
          <div class="take-head">
            <strong>${esc(sh.title)}</strong>
            <span class="badge badge-${esc(sh.status === 'completed' ? 'approved' : 'in_review')}">${esc(sh.status)}</span>
          </div>
          ${sh.file_path ? `<video controls preload="metadata" src="/media/${encodeURI(sh.file_path)}"></video>` : ''}
        </div>
      `).join('')
    : '<p class="muted">No Shorts created yet.</p>';
}

// ---------------- SCENE MODAL ----------------

async function openSceneModal(sceneId) {
  state.currentSceneId = sceneId;
  state.currentSubtab = 'takes';
  document.getElementById('sceneModal').classList.remove('hidden');
  document.querySelectorAll('.subtab-btn').forEach(b => b.classList.toggle('active', b.dataset.subtab === 'takes'));
  await renderSceneModalBody();
}

function closeSceneModal() {
  document.getElementById('sceneModal').classList.add('hidden');
}

async function renderSceneModalBody() {
  const data = await api(`/api/scenes/${state.currentSceneId}`);
  const { scene, generations, previous_scene } = data;
  document.getElementById('modalSceneId').textContent = `${scene.id} • Act ${scene.act_number} • ${scene.status}`;
  document.getElementById('modalSceneId').className = `badge badge-${scene.status}`;
  document.getElementById('modalSceneTitle').textContent = `Scene ${String(scene.scene_number).padStart(2, '0')} — ${scene.title}`;

  const body = document.getElementById('modalBody');

  if (state.currentSubtab === 'takes') {
    body.innerHTML = `
      <div class="take-card">
        <h3>Upload New Google Flow Take (.mp4)</h3>
        <form id="uploadTakeForm" class="form-row">
          <input type="file" name="file" accept="video/mp4" required />
          <input type="text" name="notes" placeholder="Take notes (optional)" class="text-input" />
          <label style="font-size:12px"><input type="checkbox" name="auto_approve" value="true" /> Auto-approve</label>
          <button type="submit" class="btn btn-primary btn-sm">Upload Take</button>
        </form>
      </div>
      ${generations.length ? generations.map(g => `
        <div class="take-card">
          <div class="take-head">
            <div>
              <strong>Take #${g.take_number}</strong> • ${esc(g.original_filename)}
              <span class="badge badge-${esc(g.status)}">${esc(g.status)}</span>
              <span class="muted">${g.width}×${g.height} @ ${g.fps}fps • ${g.duration_seconds}s • ${g.lufs ?? '—'} LUFS • Prompt v${g.prompt_version}</span>
            </div>
            <div style="display:flex;gap:6px">
              ${g.status !== 'approved' ? `<button class="btn btn-green btn-sm" onclick="approveTake('${esc(scene.id)}','${esc(g.id)}')">Approve</button>` : ''}
              ${g.status !== 'rejected' ? `<button class="btn btn-red btn-sm" onclick="rejectTake('${esc(scene.id)}','${esc(g.id)}')">Reject</button>` : ''}
            </div>
          </div>
          <video controls preload="metadata" src="/media/${encodeURI(g.file_path)}"></video>
        </div>
      `).join('') : '<p class="muted">No takes uploaded for this scene yet.</p>'}
    `;

    document.getElementById('uploadTakeForm').onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      showToast('Uploading & analyzing clip...');
      await api(`/api/scenes/${scene.id}/generations`, { method: 'POST', body: fd });
      showToast('Take uploaded!');
      await renderSceneModalBody();
      await loadEpisode(state.currentEpisodeId);
    };
  } else if (state.currentSubtab === 'flowpack') {
    const pack = await api(`/api/scenes/${scene.id}/flow-pack`);
    body.innerHTML = `
      <div class="form-row" style="justify-content:space-between">
        <strong>Assembled Google Flow Prompt (v${pack.prompt_version})</strong>
        <button class="btn btn-primary btn-sm" id="copyPackBtn">Copy Prompt to Clipboard</button>
      </div>
      <pre class="code-box" id="flowPackText">${esc(pack.assembled_prompt)}</pre>
      ${previous_scene && previous_scene.continuity_frame_path ? `
        <div class="form-group">
          <label>Previous Scene Continuity Frame (SC${String(previous_scene.scene_number).padStart(3, '0')} — ${esc(previous_scene.title)})</label>
          <img class="continuity-img" src="/media/${encodeURI(previous_scene.continuity_frame_path)}" />
        </div>
      ` : ''}
      <p class="muted">Saved pack file: <code>${esc(pack.saved_pack_path)}</code></p>
    `;
    document.getElementById('copyPackBtn').onclick = () => {
      navigator.clipboard.writeText(pack.assembled_prompt);
      showToast('Flow prompt copied!');
    };
  } else if (state.currentSubtab === 'edit') {
    body.innerHTML = `
      <form id="editSceneForm">
        <div class="form-group"><label>Scene Title</label><input class="text-input" style="width:100%" name="title" value="${esc(scene.title)}" /></div>
        <div class="form-group"><label>Video Prompt</label><textarea name="video_prompt" style="min-height:140px">${esc(scene.video_prompt)}</textarea></div>
        <div class="form-group"><label>Dialogue (English)</label><input class="text-input" style="width:100%" name="dialogue_english" value="${esc(scene.dialogue_english)}" /></div>
        <div class="form-group"><label>Camera Direction</label><input class="text-input" style="width:100%" name="camera_direction" value="${esc(scene.camera_direction)}" /></div>
        <div class="form-group"><label>Audio Direction</label><input class="text-input" style="width:100%" name="audio_direction" value="${esc(scene.audio_direction)}" /></div>
        <div class="form-group"><label>Ending Frame / Continuity Out</label><textarea name="ending_frame_note">${esc(scene.ending_frame_note)}</textarea></div>
        <div class="form-group"><label>Status</label>
          <select name="status" class="select-input">
            ${['planned','ready_for_flow','generated','in_review','approved','regenerate','rejected'].map(st =>
              `<option value="${st}" ${scene.status === st ? 'selected' : ''}>${st}</option>`
            ).join('')}
          </select>
        </div>
        <button type="submit" class="btn btn-primary">Save Changes (Creates New Prompt Version)</button>
      </form>
    `;
    document.getElementById('editSceneForm').onsubmit = async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const payload = Object.fromEntries(fd.entries());
      await api(`/api/scenes/${scene.id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      showToast('Scene updated!');
      await renderSceneModalBody();
      await loadEpisode(state.currentEpisodeId);
    };
  }
}

async function approveTake(sceneId, genId) {
  await api(`/api/scenes/${sceneId}/generations/${genId}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ notes: 'Approved in Studio Manager' }),
  });
  showToast('Take approved & continuity frame extracted!');
  await renderSceneModalBody();
  await loadEpisode(state.currentEpisodeId);
}

async function rejectTake(sceneId, genId) {
  await api(`/api/scenes/${sceneId}/generations/${genId}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ notes: 'Rejected in Studio Manager' }),
  });
  showToast('Take marked rejected');
  await renderSceneModalBody();
}

// ---------------- FORM MODALS ----------------

function openFormModal(title, html, onSubmit) {
  document.getElementById('formModalTitle').textContent = title;
  document.getElementById('formModalBody').innerHTML = html;
  document.getElementById('formModal').classList.remove('hidden');
  document.getElementById('formModalBody').querySelector('form').onsubmit = onSubmit;
}
function closeFormModal() {
  document.getElementById('formModal').classList.add('hidden');
}

function pollJob(jobId, elId, onDone) {
  const el = document.getElementById(elId);
  el.textContent = `Rendering in background (${jobId})...`;
  const timer = setInterval(async () => {
    try {
      const j = await api(`/api/jobs/${jobId}`);
      if (j.status === 'completed') {
        clearInterval(timer);
        el.textContent = `Done! Export saved: ${j.file_path}`;
        showToast('Render completed!');
        onDone();
      } else if (j.status === 'failed') {
        clearInterval(timer);
        el.textContent = `Failed: ${j.error}`;
      }
    } catch { clearInterval(timer); }
  }, 3000);
}

// ---------------- INIT & EVENTS ----------------

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    if (btn.dataset.tab === 'bible') loadBible();
  };
});

document.querySelectorAll('.subtab-btn').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.subtab-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    state.currentSubtab = btn.dataset.subtab;
    renderSceneModalBody();
  };
});

document.getElementById('episodeSelect').onchange = (e) => loadEpisode(e.target.value);
document.getElementById('sceneSearch').oninput = (e) => { state.search = e.target.value; renderScenes(); };

document.getElementById('newEpisodeBtn').onclick = () => {
  const nextNum = (state.overview?.episodes?.length || 0) + 1;
  openFormModal('Create New Episode', `
    <form>
      <div class="form-group"><label>Episode Number</label><input class="text-input" type="number" name="episode_number" value="${nextNum}" required /></div>
      <div class="form-group"><label>Title</label><input class="text-input" style="width:100%" name="title" placeholder="e.g. Lilo and the Whispering Cloud" required /></div>
      <div class="form-group"><label>Premise</label><textarea name="premise" placeholder="Short story premise..."></textarea></div>
      <div class="form-group"><label>Planned Scene Count</label><input class="text-input" type="number" name="planned_scene_count" value="45" /></div>
      <button type="submit" class="btn btn-primary">Create Episode</button>
    </form>
  `, async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const res = await api('/api/episodes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        episode_number: Number(fd.get('episode_number')),
        title: fd.get('title'),
        premise: fd.get('premise'),
        planned_scene_count: Number(fd.get('planned_scene_count')),
      }),
    });
    closeFormModal();
    showToast(`Created ${res.episode_id}!`);
    await loadOverview(res.episode_id);
  });
};

document.getElementById('newSceneBtn').onclick = () => {
  const nextNum = (state.episodeData?.scenes?.length || 0) + 1;
  openFormModal(`Add Scene to ${state.currentEpisodeId}`, `
    <form>
      <div class="form-row">
        <div class="form-group"><label>Scene #</label><input class="text-input small" type="number" name="scene_number" value="${nextNum}" required /></div>
        <div class="form-group"><label>Act #</label><input class="text-input small" type="number" name="act_number" value="1" required /></div>
      </div>
      <div class="form-group"><label>Title</label><input class="text-input" style="width:100%" name="title" required /></div>
      <div class="form-group"><label>Video Prompt</label><textarea name="video_prompt"></textarea></div>
      <div class="form-group"><label>Dialogue (Albanian)</label><input class="text-input" style="width:100%" name="dialogue_albanian" /></div>
      <button type="submit" class="btn btn-primary">Add Scene</button>
    </form>
  `, async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await api(`/api/episodes/${state.currentEpisodeId}/scenes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        scene_number: Number(fd.get('scene_number')),
        act_number: Number(fd.get('act_number')),
        title: fd.get('title'),
        video_prompt: fd.get('video_prompt'),
        dialogue_albanian: fd.get('dialogue_albanian'),
      }),
    });
    closeFormModal();
    showToast('Scene added!');
    await loadEpisode(state.currentEpisodeId);
  });
};

document.getElementById('uploadAssetBtn').onclick = () => {
  openFormModal('Upload Reference Image', `
    <form>
      <div class="form-group"><label>Entity Type</label>
        <select name="entity_type" class="select-input">
          <option value="character">character</option>
          <option value="environment">environment</option>
          <option value="object">object</option>
          <option value="world_style">world_style</option>
        </select>
      </div>
      <div class="form-group"><label>Entity ID (e.g. CHAR_LILO, ENV_COTTAGE, WORLD_STYLE)</label><input class="text-input" style="width:100%" name="entity_id" value="CHAR_LILO" required /></div>
      <div class="form-group"><label>Label</label><input class="text-input" style="width:100%" name="label" placeholder="Lilo Front Reference v1" required /></div>
      <div class="form-group"><label>Image File</label><input type="file" name="file" accept="image/*" required /></div>
      <button type="submit" class="btn btn-primary">Upload</button>
    </form>
  `, async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await api('/api/bible/assets', { method: 'POST', body: fd });
    closeFormModal();
    showToast('Reference asset uploaded!');
    await loadBible();
  });
};

document.getElementById('runExportBtn').onclick = async () => {
  const trans = Number(document.getElementById('exportTransDur').value || 0.6);
  const job = await api(`/api/episodes/${state.currentEpisodeId}/export`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ transition_seconds: trans }),
  });
  pollJob(job.job_id, 'exportJobStatus', () => loadEpisode(state.currentEpisodeId));
};

document.getElementById('runShortBtn').onclick = async () => {
  const title = document.getElementById('shortTitle').value.trim();
  const checked = [...document.querySelectorAll('input[name="shortScene"]:checked')].map(el => el.value);
  if (!title || !checked.length) return showToast('Enter a title and select at least 1 scene');
  const job = await api(`/api/episodes/${state.currentEpisodeId}/shorts`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, scene_ids: checked }),
  });
  pollJob(job.job_id, 'shortJobStatus', () => loadEpisode(state.currentEpisodeId));
};

loadOverview();
