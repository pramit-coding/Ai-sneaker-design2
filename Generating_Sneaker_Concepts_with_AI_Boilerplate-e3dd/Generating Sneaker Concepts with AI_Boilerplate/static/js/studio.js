/* ═══════════════════════════════════════════════════════════
   LESSON 2 — Generating Sneaker Concepts with AI
   GOAL: Send form data to /generate and display the concept.
   ═══════════════════════════════════════════════════════════ */

(function () {
  'use strict';

  const generateBtn  = document.getElementById('generateBtn');
  const formError    = document.getElementById('formError');
  const emptyState   = document.getElementById('emptyState');
  const loadingState = document.getElementById('loadingState');
  const loaderText   = document.getElementById('loaderText');
  const result       = document.getElementById('result');

  // Chip selection (from Lesson 1)
  document.querySelectorAll('.chip-group').forEach(group => {
    const hiddenInput = document.getElementById(group.dataset.field);
    group.querySelectorAll('.chip').forEach(chip => {
      chip.addEventListener('click', () => {
        group.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        if (hiddenInput) hiddenInput.value = chip.dataset.value;
      });
    });
  });

  // Color sync (from Lesson 1)
  function syncColor(pid, tid) {
    const p = document.getElementById(pid), t = document.getElementById(tid);
    if (!p || !t) return;
    p.addEventListener('input', () => t.value = p.value);
    t.addEventListener('input', () => { if (/^#[0-9A-Fa-f]{6}$/.test(t.value)) p.value = t.value; });
  }
  syncColor('primary_color', 'primary_color_text');
  syncColor('accent_color',  'accent_color_text');

  const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');


  // TODO 1: Write collectPrefs()
  // Return object with: style, material, occasion,
  // primary_color, accent_color, inspiration



  // TODO 2: Write renderConcept(c)
  // Populate: resultName, resultTagline, resultDesc,
  // resultPrice, resultAudience, resultTags,
  // materialsList (<li> items), featuresList (<li> items), soleText


  // TODO 3: Wire Generate button
  // On click: disable button, show loadingState
  // POST to /generate with collectPrefs() as JSON body
  // On success: call renderConcept, hide loadingState, show result
  // On error: show formError
  // Re-enable button in finally
generateBtn && generateBtn.addEventListener('click', async() => {
  formError .textContent = '';
  generateBtn.disabled = true;
  emptyState && emptyState.classList.add('hidden');
  result && result.classList.add('hidden');
  loadingState && loadingState.classList.remove('hidden');

  const prefs = {
    style: document.getElementById('style').value,
    material: document.getElementById('material').value,
    occasion: document.getElementById('occasion').value,
    primary_color: document.getElementById('primary_color').value,
    accent_color: document.getElementById('accent_color').value,
    inspiration: document.getElementById('inspiration').value.trim(),
  };

  try {
    const resp = await fetch('/generate', {method: 'POST', header: {'Content-Type': 'application/json'}, body: JSON.stringify(prefs),});
    const data = await resp.json();
    loadingState && loadingState.classList.add('hidden');
    if (data.error) {
    emptyState && emptyState.classList.remove('hidden');  
    formError.textConent = data.error;
  } else {
    const c = data.concpt;
    result && result.classList.remove('hidden');
    document.getElementById('resultName').textContent =c.name|| '';
    document.getElementById('resultTagline').textContent =c.tagline || ''; 
    document.getElementById('resultDesc').textContent = c.decription || '';
    document.getElementById('resultPrice').textContent =c.retail_price || '';
    document.getElementById('resultAudience').textContent =c.target_audience ||'';
    document.getElementById('resultTags').textContent = (c.style_tags || []).join(' . ');
    document.getElementById('materialsList').innerHTML = (c.materials || []).map(m => `<li>${ escHtml(m) }</li>`).join('');
    document.getElementById('FeaturesList').innerHTML = (c.Features || []).map(F => `<li>${escHtml(F)}</li>`).join('');
    document.getElementById('soleText').textContent = c.sole_type || '-';}
  }
  catch(err) {
    loadingState && loadingState.classList.add('hidden');
    emptyState && emptyState.classList.remove('hidden');
    formError.textContent = 'Network error:' + err.message;
  }

  generateBtn.disabled = false;
});

document.getElementById('regeBtn') && document.getElementById('regenBtn').addEventListener
('click', () => {
  result && result.classList.add('hidden');
  emptyState && emptyState.classList.remove('hidden');
  formError.textContent = '';
});
})();