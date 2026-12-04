document.addEventListener('DOMContentLoaded', function () {
  var t = document.querySelector('.nav-toggle');
  var links = document.querySelector('nav.links');
  if (t && links) t.addEventListener('click', function () { links.classList.toggle('open'); });
  var y = document.querySelector('.year');
  if (y) y.textContent = new Date().getFullYear();

  var gm = document.getElementById('give-modal');
  if (gm) {
    var openBtn = document.getElementById('give-open');
    var closeBtn = gm.querySelector('.modal-close');
    var openM = function(){ gm.hidden = false; document.body.style.overflow = 'hidden'; };
    var closeM = function(){ gm.hidden = true; document.body.style.overflow = ''; };
    if (openBtn) openBtn.addEventListener('click', openM);
    closeBtn.addEventListener('click', closeM);
    gm.addEventListener('click', function(e){ if (e.target === gm) closeM(); });
    document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !gm.hidden) closeM(); });
    var copyBtn = document.getElementById('copy-acct');
    if (copyBtn) copyBtn.addEventListener('click', function(){
      navigator.clipboard.writeText('0110392494').then(function(){
        copyBtn.textContent = 'Account number copied';
        setTimeout(function(){ copyBtn.textContent = 'Copy account number'; }, 2000);
      }).catch(function(){});
    });
  }
});
