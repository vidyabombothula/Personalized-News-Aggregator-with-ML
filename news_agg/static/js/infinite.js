
document.addEventListener('DOMContentLoaded', function(){
  const btn = document.getElementById('loadMore');
  if(!btn) return;
  btn.addEventListener('click', async function(){
    const next = btn.dataset.next;
    const params = new URLSearchParams(window.location.search);
    params.set('page', next);
    params.set('ajax', '1');
    const url = `/?${params.toString()}`;
    const res = await fetch(url, { headers: {'X-Requested-With':'XMLHttpRequest'} });
    const html = await res.text();
    const feed = document.getElementById('feed');
    const temp = document.createElement('div');
    temp.innerHTML = html;
    const cards = temp.querySelector('.cards');
    if(cards){ feed.appendChild(cards); }
    // increment or hide button
    const nextPage = parseInt(next,10)+1;
    btn.dataset.next = nextPage;
    if(!html.trim()){ btn.style.display='none'; }
  });
});
