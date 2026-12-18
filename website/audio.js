// 「音声で聴く」プレーヤー。続きの位置を覚え、速さを変えられ、スマホのロック画面からも操作できる。
(function () {
  var box = document.getElementById('audioPlayer');
  if (!box) return;
  var audio = box.querySelector('audio');
  var btn = box.querySelector('.ap__play');
  var bar = box.querySelector('.ap__bar');
  var fill = box.querySelector('.ap__fill');
  var cur = box.querySelector('.ap__cur');
  var dur = box.querySelector('.ap__dur');
  var speeds = box.querySelectorAll('.ap__speed');
  var ep = box.getAttribute('data-ep');
  var next = box.getAttribute('data-next');
  var KEY_POS = 'fukanzen-audio-pos-' + ep, KEY_RATE = 'fukanzen-audio-rate';

  function fmt(t) { t = Math.max(0, Math.floor(t || 0)); var m = Math.floor(t / 60), s = t % 60; return m + ':' + (s < 10 ? '0' : '') + s; }
  function setRate(r) {
    audio.playbackRate = r;
    speeds.forEach(function (b) { b.classList.toggle('is-active', parseFloat(b.dataset.rate) === r); });
    try { localStorage.setItem(KEY_RATE, r); } catch (e) {}
  }
  var savedRate = parseFloat(localStorage.getItem(KEY_RATE) || '1');
  setRate(savedRate);
  speeds.forEach(function (b) { b.addEventListener('click', function () { setRate(parseFloat(b.dataset.rate)); }); });

  var restored = false;
  function onMeta() {
    dur.textContent = fmt(audio.duration);
    var p = parseFloat(localStorage.getItem(KEY_POS) || '0');
    if (!restored && p > 5 && p < audio.duration - 10) audio.currentTime = p;
    restored = true;
    audio.playbackRate = parseFloat(localStorage.getItem(KEY_RATE) || '1');
  }
  if (audio.readyState >= 1) onMeta(); else audio.addEventListener('loadedmetadata', onMeta);
  btn.addEventListener('click', function () { audio.paused ? audio.play() : audio.pause(); });
  audio.addEventListener('play', function () { box.classList.add('is-playing'); btn.setAttribute('aria-label', '一時停止'); });
  audio.addEventListener('pause', function () { box.classList.remove('is-playing'); btn.setAttribute('aria-label', '再生'); });
  var last = 0;
  audio.addEventListener('timeupdate', function () {
    if (audio.duration) fill.style.width = (audio.currentTime / audio.duration * 100) + '%';
    cur.textContent = fmt(audio.currentTime);
    if (Math.abs(audio.currentTime - last) > 3) { last = audio.currentTime; try { localStorage.setItem(KEY_POS, audio.currentTime); } catch (e) {} }
  });
  audio.addEventListener('ended', function () {
    try { localStorage.removeItem(KEY_POS); } catch (e) {}
    box.classList.add('is-ended');
  });
  function seek(e) {
    var r = bar.getBoundingClientRect();
    var x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
    if (audio.duration) audio.currentTime = Math.min(1, Math.max(0, x / r.width)) * audio.duration;
  }
  bar.addEventListener('click', seek);
  bar.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') audio.currentTime += 15;
    if (e.key === 'ArrowLeft') audio.currentTime -= 15;
  });
  box.querySelector('.ap__back').addEventListener('click', function () { audio.currentTime = Math.max(0, audio.currentTime - 15); });
  box.querySelector('.ap__fwd').addEventListener('click', function () { audio.currentTime += 30; });

  // スクロールしても操作できるよう、再生中は画面下に小さく固定する
  var anchor = document.getElementById('audioAnchor');
  function dock(on) {
    if (on === box.classList.contains('is-docked')) return;
    if (on) anchor.style.height = box.offsetHeight + 'px';
    box.classList.toggle('is-docked', on);
    if (!on) anchor.style.height = '';
  }
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    dock(!es[0].isIntersecting && !audio.paused && es[0].boundingClientRect.top < 0);
  }) : null;
  if (io && anchor) io.observe(anchor);
  audio.addEventListener('pause', function () { dock(false); });

  if ('mediaSession' in navigator) {
    navigator.mediaSession.metadata = new MediaMetadata({
      title: box.getAttribute('data-title'), artist: '不完全な神々 ～日本神話物語～',
      artwork: [{ src: box.getAttribute('data-art'), sizes: '640x640', type: 'image/png' }]
    });
    navigator.mediaSession.setActionHandler('seekbackward', function () { audio.currentTime -= 15; });
    navigator.mediaSession.setActionHandler('seekforward', function () { audio.currentTime += 30; });
    if (next) navigator.mediaSession.setActionHandler('nexttrack', function () { location.href = next + '#listen'; });
  }
  // 前の話の最後から「次の話へ」で来たときは、すぐ聴けるように
  if (location.hash === '#listen') { box.scrollIntoView({ block: 'center' }); }
})();
