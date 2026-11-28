/* Interações do site (menu, abas, guia, vídeo, animação da bioimpedância). Sem dependências externas. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* menu no celular */
  var menu = $('mobile-menu'), toggle = $('menu-toggle');
  if (menu && toggle) {
    var closeMenu = function () {
      menu.classList.add('hidden');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Abrir menu');
      toggle.textContent = '☰';
    };
    toggle.addEventListener('click', function () {
      var open = menu.classList.toggle('hidden') === false;
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
      toggle.textContent = open ? '✕' : '☰';
    });
    menu.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', closeMenu); });
  }

  /* guia que abre e fecha na página inicial */
  var guide = $('guide-panel'), guideOpen = $('guide-open'), guideClose = $('guide-close');
  if (guide && guideOpen && guideClose) {
    guideOpen.addEventListener('click', function () { guide.hidden = false; guideOpen.setAttribute('aria-expanded', 'true'); guideClose.focus(); });
    guideClose.addEventListener('click', function () { guide.hidden = true; guideOpen.setAttribute('aria-expanded', 'false'); guideOpen.focus(); });
  }

  /* abas da prévia do Nutroterapia de Bolso */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  var selectTab = function (index) {
    tabs.forEach(function (tab, i) {
      tab.setAttribute('aria-selected', String(i === index));
      tab.tabIndex = i === index ? 0 : -1;
      $(tab.getAttribute('aria-controls')).hidden = i !== index;
    });
  };
  tabs.forEach(function (tab, index) {
    tab.addEventListener('click', function () { selectTab(index); });
    tab.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        var next = (index + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
        selectTab(next);
        tabs[next].focus();
      }
    });
  });

  /* faixa de vídeo: toca quando aparece na tela, com botões de pausa e de som */
  var video = $('routine-video'), sound = $('video-sound-toggle'), play = $('video-play-toggle');
  if (video && sound && play) {
    var wantSound = true, unlockActive = false;
    var sync = function () {
      var muted = video.muted;
      sound.setAttribute('aria-label', muted ? 'Ativar som' : 'Desativar som');
      $('video-sound-label').textContent = muted ? 'Ativar som' : 'Desativar som';
      $('video-sound-icon').textContent = muted ? '🔇' : '🔊';
      play.setAttribute('aria-label', video.paused ? 'Reproduzir vídeo' : 'Pausar vídeo');
      $('video-play-label').textContent = video.paused ? 'Reproduzir vídeo' : 'Pausar vídeo';
      play.querySelector('[aria-hidden]').textContent = video.paused ? '▶' : 'Ⅱ';
    };
    var events = ['click', 'touchend', 'keydown'];
    var removeUnlock = function () {
      if (!unlockActive) return;
      events.forEach(function (type) { document.removeEventListener(type, unlock, true); });
      unlockActive = false;
    };
    var unlock = function (event) {
      if (event.target === sound || event.target === play) return;
      if (wantSound && video.muted) { video.muted = false; sync(); removeUnlock(); }
    };
    var armUnlock = function () {
      if (wantSound && video.muted && !unlockActive) {
        events.forEach(function (type) { document.addEventListener(type, unlock, true); });
        unlockActive = true;
      }
    };
    var playWithSound = function () {
      video.muted = false; sync();
      var attempt = video.play();
      if (attempt && typeof attempt.catch === 'function') {
        attempt.catch(function () { video.muted = true; sync(); armUnlock(); return video.play().catch(function () {}); });
      }
    };
    video.muted = false;
    sound.addEventListener('click', function () {
      if (video.muted) { wantSound = true; video.muted = false; } else { wantSound = false; video.muted = true; removeUnlock(); }
      sync();
    });
    play.addEventListener('click', function () {
      if (video.paused) { if (wantSound) playWithSound(); else video.play().catch(sync); } else { video.pause(); }
      sync();
    });
    video.addEventListener('play', sync);
    video.addEventListener('pause', sync);
    video.addEventListener('volumechange', function () { sync(); if (wantSound && video.muted) armUnlock(); else if (!video.muted) removeUnlock(); });
    sync();
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.intersectionRatio >= 0.6 && !reduceMotion && video.paused) {
            if (wantSound) playWithSound(); else video.play().catch(function () {});
          } else if (e.intersectionRatio < 0.2 && !video.paused) {
            video.pause();
          }
        });
      }, { threshold: [0, 0.2, 0.6] }).observe($('video-strip'));
    }
  }

  /* animação ilustrativa da bioimpedância */
  var phone = $('bio-phone');
  if (phone && !reduceMotion && 'IntersectionObserver' in window) {
    var scenes = Array.prototype.slice.call(phone.querySelectorAll('.bio-scene')), scene = 0, timer = null;
    var rotate = function () {
      scenes[scene].classList.remove('active');
      scene = (scene + 1) % scenes.length;
      scenes[scene].classList.add('active');
    };
    new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting && !timer) timer = setInterval(rotate, 4300);
        else if (!e.isIntersecting) { clearInterval(timer); timer = null; }
      });
    }, { threshold: 0.3 }).observe(phone);
  }

  /* copiar telefone da clínica */
  document.querySelectorAll('[data-copy]').forEach(function (button) {
    button.addEventListener('click', function () {
      var value = button.getAttribute('data-copy');
      var feedback = $(button.getAttribute('data-copy-feedback'));
      var done = function (ok) { if (feedback) feedback.textContent = ok ? 'Telefone copiado: ' + value : 'Não foi possível copiar. Telefone: ' + value; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(value).then(function () { done(true); }, function () { done(false); });
      } else {
        var input = document.createElement('textarea');
        input.value = value; input.style.position = 'fixed'; input.style.opacity = '0';
        document.body.appendChild(input); input.select();
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
        input.remove(); done(ok);
      }
    });
  });
})();
