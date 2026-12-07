const MangoLens = (() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const fmt = n => Number(n).toLocaleString('id-ID');
  const valid = f => /\.(jpe?g|png)$/i.test(f.name) && f.size <= 10 * 1024 * 1024;
  
  // --- SISTEM IDENTITAS BROWSER (TANPA LOGIN) ---
  const getGuestId = () => {
    let id = localStorage.getItem('mangolens_guest_id');
    if (!id) {
      id = (typeof crypto !== 'undefined' && crypto.randomUUID) 
           ? crypto.randomUUID() 
           : 'guest-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
      try {
        localStorage.setItem('mangolens_guest_id', id);
      } catch (e) {
        console.warn("localStorage diblokir, menggunakan ID sementara.");
      }
    }
    document.cookie = `mangolens_guest_id=${id}; path=/; max-age=31536000; SameSite=Lax`;
    return id;
  };
  const BROWSER_ID = getGuestId();
  // ----------------------------------------------

  const note = (el, type, text) => {
    if(!el) return;
    const c = { err: 'border-red-300 bg-red-50 text-red-800', ok: 'border-green-300 bg-green-50 text-green-800', warn: 'border-yellow-300 bg-yellow-50 text-yellow-800' }[type];
    el.innerHTML = text ? `<div class="flex gap-3 rounded-xl border ${c} p-4 text-sm"><span>${text}</span></div>` : '';
  };

  const icons = () => window.lucide && lucide.createIcons();

  function bindDrop(zone, input, onFile) {
    if(!zone || !input) return;
    zone.addEventListener('click', e => { if (e.target !== input) input.click(); });
    zone.addEventListener('keydown', e => { 
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); } 
    });
    ['dragenter', 'dragover'].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.add('border-mango'); }));
    ['dragleave', 'drop'].forEach(ev => zone.addEventListener(ev, e => { e.preventDefault(); zone.classList.remove('border-mango'); }));
    zone.addEventListener('drop', e => onFile(e.dataTransfer.files[0]));
    input.addEventListener('change', () => {
      if (input.files.length > 0) onFile(input.files[0]);
    });
  }

  // ================= HALAMAN DETEKSI =================
  function initDetection() {
    let file = null, urls = {};
    const dz = $('#dz'), fi = $('#fi'), viewer = $('#viewer'), img = $('#vImg'), strip = $('#strip'), tools = $('#tools'), msg = $('#dMsg');
    if (!dz) return; // Berhenti jika bukan di halaman deteksi

    const labels = { asli: 'Gambar asli', yolo: 'Segmentasi YOLO', morfologi: 'Hasil morfologi', akhir: 'Overlay area gejala' };
    
    const show = k => {
      if (!urls[k]) return;
      img.src = urls[k]; $('#vLabel').textContent = labels[k];
      $$('[data-stage]').forEach(b => { const on = b.dataset.stage === k; b.classList.toggle('bg-bone', on); b.classList.toggle('text-forest-900', on); b.classList.toggle('text-sage-200', !on); });
    };
    
    const reveal = on => { dz.classList.toggle('hidden', on); viewer.classList.toggle('hidden', !on); viewer.classList.toggle('grid', on); strip.classList.toggle('hidden', !on); strip.classList.toggle('grid', on); tools.classList.toggle('hidden', !on); tools.classList.toggle('flex', on); };
    const resetPanel = () => { $$('[data-f]').forEach(e => e.textContent = '-'); $('#after').classList.add('hidden'); $('#after').classList.remove('flex'); $('#leafNote').classList.add('hidden'); $$('[data-stage]').forEach(b => b.disabled = b.dataset.stage !== 'asli'); };
    
    const setFile = f => {
      if (!f) return;
      if (!valid(f)) return note(msg, 'err', 'Gunakan file JPG, JPEG, atau PNG maksimal 10 MB.');
      file = f; urls = { asli: URL.createObjectURL(f) }; note(msg, '', ''); resetPanel(); reveal(true); show('asli');
    };
    
    if (dz && fi) bindDrop(dz, fi, setFile);
    if ($('#btnChange')) $('#btnChange').onclick = () => fi.click();
    if ($('#btnRemove')) $('#btnRemove').onclick = () => { file = null; urls = {}; fi.value = ''; reveal(false); resetPanel(); note(msg, '', ''); };
    
    $$('[data-stage]').forEach(b => b.onclick = () => show(b.dataset.stage));
    
    if ($('#btnAnalyze')) {
      $('#btnAnalyze').onclick = async () => {
        if (!file) return;
        const fd = new FormData(); 
        fd.append('gambar', file);
        
        // KIRIM BROWSER ID KE SERVER
        fd.append('browser_id', BROWSER_ID);
        
        const ld = $('#loading'); ld.classList.remove('hidden'); ld.classList.add('grid'); note(msg, '', '');
        try {
          const res = await fetch('/api/deteksi', { method: 'POST', body: fd }); const d = await res.json();
          if (!d.ok) return note(msg, d.model_ready === false ? 'warn' : 'err', d.message);
          const h = d.hasil; urls = { asli: urls.asli, ...h.gambar, asli: urls.asli };
          $$('[data-stage]').forEach(b => b.disabled = false); show('akhir');
          const set = (k, v) => $(`[data-f="${k}"]`).textContent = v;
          set('penyakit', h.penyakit ?? 'Tidak terdeteksi'); set('confidence', h.confidence != null ? h.confidence + '%' : '-');
          set('total_piksel_daun', fmt(h.total_piksel_daun) + ' px'); set('piksel_gejala', fmt(h.piksel_gejala) + ' px');
          set('persentase_gejala', h.persentase_gejala + '%'); set('waktu_proses', h.waktu_proses + ' detik');
          if (h.sumber_mask_daun === 'perkiraan') { const n = $('#leafNote'); n.textContent = 'Total piksel daun dihitung dari perkiraan warna.'; n.classList.remove('hidden'); }
          if ($('#lnkMorf')) $('#lnkMorf').href = '/morfologi?mask=' + encodeURIComponent(h.gambar.morfologi.split('/').pop());
          const ln = $('#lnkDetail'); if (d.riwayat_id && ln) { ln.href = '/riwayat/' + d.riwayat_id; ln.classList.remove('hidden'); ln.classList.add('inline-flex'); }
          $('#after').classList.remove('hidden'); $('#after').classList.add('flex');
          note(msg, 'ok', d.riwayat_id ? 'Analisis selesai dan tersimpan ke riwayat.' : 'Analisis selesai. (Database belum terhubung)');
        } catch { note(msg, 'err', 'Tidak dapat menghubungi server. Pastikan aplikasi Flask berjalan.'); }
        finally { ld.classList.add('hidden'); ld.classList.remove('grid'); }
      };
    }
  }

  // ================= HALAMAN MORFOLOGI =================
  const EXPLAIN = {
    erosion: ['Erosion', 'Mengikis tepi objek putih.'],
    dilation: ['Dilation', 'Memperluas objek putih.'],
    opening: ['Opening', 'Menghapus bintik putih kecil (noise).'],
    closing: ['Closing', 'Menutup lubang dan celah kecil.'],
  };

  function initMorphology() {
    let file = null, op = 'opening', k = 5;
    const run = $('#mRun'), all = $('#mAll'), msg = $('#mMsg');
    if(!run) return; 
    
    const maskFile = $('#maskFile') ? $('#maskFile').value : '';
    
    const frame = (el, src, alt) => { 
        if(el) el.innerHTML = `<img src="${src}" alt="${alt}">`; 
    };
    
    const text = () => { 
      const explainEl = $('#explain');
      if(explainEl) explainEl.innerHTML = `<b>${EXPLAIN[op][0]}.</b> ${EXPLAIN[op][1]}`; 
      const capAfterEl = $('#capAfter');
      if(capAfterEl) capAfterEl.textContent = `Mask sesudah · ${EXPLAIN[op][0]} ${k}×${k}`; 
      const itValEl = $('#itVal');
      if(itValEl) itValEl.textContent = $('#it').value; 
    };
    
    const ready = () => { 
        if(run && all) run.disabled = all.disabled = !(file || maskFile); 
    };
    
    const setFile = f => {
      if (!f) return;
      if (!valid(f)) return note(msg, 'err', 'Gunakan file JPG, JPEG, atau PNG maksimal 10 MB.');
      file = f; 
      const nameEl = $('#mName');
      if(nameEl) nameEl.textContent = f.name; 
      note(msg, '', ''); 
      frame($('#fBefore'), URL.createObjectURL(f), 'Gambar masukan'); 
      ready();
    };
    
    if($('#mFile')) {
      $('#mFile').addEventListener('change', function() {
        if (this.files.length > 0) setFile(this.files[0]);
      });
    }
    
    if (maskFile) frame($('#fBefore'), '/static/results/' + maskFile, 'Mask hasil deteksi');
    
    $$('#ops .seg').forEach(b => {
      b.onclick = () => {
        $$('#ops .seg').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        op = b.dataset.op; 
        text();
      };
    });

    $$('#ks .seg').forEach(b => {
      b.onclick = () => {
        $$('#ks .seg').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        k = Number(b.dataset.k); 
        text();
      };
    });

    if($('#it')) $('#it').oninput = text;
    
    const send = async operasi => {
      const fd = new FormData();
      if (file) fd.append('gambar', file); else fd.append('mask_file', maskFile);
      fd.append('operasi', operasi); fd.append('kernel', k); fd.append('iterasi', $('#it').value);
      fd.append('sumber', $('input[name=sumber]:checked').value); fd.append('invert', $('#invert').checked ? '1' : '0');
      
      run.disabled = all.disabled = true; 
      note(msg, '', '');
      run.innerHTML = 'Memproses...';
      
      try {
        const res = await fetch('/api/morfologi', { method: 'POST', body: fd });
        const d = await res.json();
        
        if (!d.ok) {
          note(msg, 'err', d.message);
          return;
        }
        
        frame($('#fBefore'), d.sebelum, 'Mask sebelum'); 
        if($('#pB')) $('#pB').textContent = fmt(d.piksel_sebelum);
        
        const grid = $('#allGrid');
        if (operasi === 'semua') {
          grid.classList.remove('hidden'); grid.classList.add('grid');
          grid.innerHTML = Object.entries(d.semua).map(([n, v]) => `<figure class="overflow-hidden rounded-2xl bg-[#0a1c0d]"><div class="aspect-square"><img src="${v.gambar}" alt="${n}" class="h-full w-full object-contain"></div><figcaption class="px-3 py-2 text-xs text-white/70"><b class="capitalize text-white">${n}</b> · ${fmt(v.piksel)} px</figcaption></figure>`).join('');
          note(msg, 'ok', `Keempat operasi dijalankan.`);
        } else {
          grid.classList.add('hidden'); grid.classList.remove('grid');
          frame($('#fAfter'), d.sesudah, 'Mask sesudah'); 
          if($('#pA')) $('#pA').textContent = fmt(d.piksel_sesudah);
          const diff = d.piksel_sesudah - d.piksel_sebelum;
          const pct = d.piksel_sebelum ? (diff / d.piksel_sebelum * 100).toFixed(1) : '0.0';
          if($('#pD')) $('#pD').textContent = `${diff > 0 ? '+' : ''}${pct}%`;
          note(msg, 'ok', 'Operasi morfologi selesai.');
        }
      } catch (e) { 
        note(msg, 'err', 'Tidak dapat menghubungi server.'); 
      } finally { 
        run.disabled = all.disabled = false; 
        run.innerHTML = '<i data-lucide="play-circle" class="w-5 h-5"></i> Proses Sekarang';
        if(window.lucide) lucide.createIcons();
      }
    };
    
    if(run) run.onclick = () => send(op); 
    if(all) all.onclick = () => send('semua');
    
    text(); 
    ready();
  }

  // ================= HALAMAN INFORMASI PENYAKIT =================
  function initDiseases() {
    const cells = $$('#dGrid > [data-nama]');
    const search = $('#dSearch');
    if(search){
        search.addEventListener('input', e => {
          const q = e.target.value.trim().toLowerCase(); let n = 0;
          cells.forEach(c => { const hit = c.dataset.nama.includes(q); c.style.display = hit ? '' : 'none'; n += hit; });
          if($('#dEmpty')) $('#dEmpty').classList.toggle('hidden', n > 0);
        });
    }
  }

  return { initDetection, initMorphology, initDiseases };
})();

// Script Navbar & Animasi Scroll
document.addEventListener("DOMContentLoaded", function() {
    const reveals = document.querySelectorAll(".reveal");
    const revealOnScroll = () => {
        const windowHeight = window.innerHeight;
        reveals.forEach((reveal) => {
            if (reveal.getBoundingClientRect().top < windowHeight - 100) reveal.classList.add("active");
        });
    };
    window.addEventListener("scroll", revealOnScroll);
    revealOnScroll(); 

    const navbarContainer = document.getElementById('navbar-container');
const navbar = document.getElementById('navbar');
if (navbarContainer && navbar) {
    const onScroll = () => {
        if (window.scrollY > 20) {
            navbarContainer.classList.add('top-2');
            navbar.classList.add('h-14', 'shadow-xl');
            navbar.classList.remove('h-16');
        } else {
            navbarContainer.classList.remove('top-2');
            navbar.classList.remove('h-14', 'shadow-xl');
            navbar.classList.add('h-16');
        }
    };
    window.addEventListener('scroll', onScroll);
    onScroll();
}

    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', function() {
            mobileMenu.classList.toggle('hidden');
        });
    }
});