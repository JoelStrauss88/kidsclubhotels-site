(function () {
  'use strict';

  /* ── Data ── */
  const data = JSON.parse(document.getElementById('hotel-data').textContent);

  /* ── Elements ── */
  const countEl     = document.getElementById('result-count');
  const areaEl      = document.getElementById('area');
  const countryEl   = document.getElementById('country');
  const budgetEl    = document.getElementById('budget');
  const englishEl   = document.getElementById('english-club');
  const actBtn      = document.getElementById('activities-btn');
  const actPanel    = document.getElementById('activities-panel');
  const searchBtn   = document.getElementById('search-btn');

  /* Cards are in the page HTML; this script only shows, hides and counts them. */
  const cards = new Map(Array.from(document.querySelectorAll('#results .card')).map(c => [c.dataset.slug, c]));

  /* ── Active filter values ── */
  function currentFilters() {
    const area       = areaEl    ? areaEl.value    : '';
    const country    = countryEl ? countryEl.value : '';
    const budget     = budgetEl  ? budgetEl.value  : '';
    const englishOnly = englishEl ? englishEl.checked : false;
    const activities = Array.from(
      document.querySelectorAll('input[name="activity"]:checked')
    ).map(i => i.value);
    return { area, country, budget, englishOnly, activities };
  }

  /* ── Render results ── */
  function render() {
    const { area, country, budget, englishOnly, activities } = currentFilters();
    let shown = 0;

    data.forEach(h => {
      const match =
        (!area || h.area === area) &&
        (!country || h.country === country) &&
        (!budget || h.budget_tier === budget) &&
        (!englishOnly || h.kids_club.english === 'club') &&
        (!activities.length || activities.some(a => (h.activity_tags || []).includes(a)));
      const card = cards.get(h.slug);
      if (card) card.hidden = !match;
      if (match) shown++;
    });

    if (!countEl) return;
    let text = shown === 0
      ? 'No hotels match these filters. Try removing one.'
      : `${shown} of ${data.length} hotels match.`;
    if (englishOnly && shown > 0) {
      text += ' English is based on guest reviews and listings, so confirm it with the hotel.';
    }
    countEl.textContent = text;
  }

  /* ── Activities toggle ── */
  if (actBtn && actPanel) {
    actBtn.addEventListener('click', () => {
      const hidden = actPanel.hasAttribute('hidden');
      actBtn.setAttribute('aria-expanded', String(hidden));
      if (hidden) {
        actPanel.removeAttribute('hidden');
        actBtn.textContent = 'Activities ▴';
      } else {
        actPanel.setAttribute('hidden', '');
        actBtn.textContent = 'Activities ▾';
      }
    });
  }

  /* ── Search button scrolls to results ── */
  if (searchBtn) {
    searchBtn.addEventListener('click', () => {
      const sec = document.getElementById('results-section');
      if (sec) sec.scrollIntoView({ behavior: 'smooth' });
    });
  }

  /* ── Live filter on any change ── */
  document.addEventListener('change', (e) => {
    const el = e.target;
    if (
      el === areaEl || el === countryEl || el === budgetEl || el === englishEl ||
      el.name === 'activity'
    ) {
      render();
    }
  });

  /* ── Leaflet map ── */
  function initMap() {
    if (typeof L === 'undefined') return;
    const mapEl = document.getElementById('hotel-map');
    if (!mapEl) return;

    const map = L.map('hotel-map').setView([47.0, 12.0], 6);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 18
    }).addTo(map);

    // Custom green circle marker
    function greenIcon() {
      return L.divIcon({
        className: '',
        html: `<div style="
          width:28px;height:28px;
          background:#1E4035;
          border:3px solid #fff;
          border-radius:50%;
          box-shadow:0 2px 6px rgba(0,0,0,0.3);
        "></div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
        popupAnchor: [0, -16]
      });
    }

    data.forEach(h => {
      if (!h.lat || !h.lng) return;
      const marker = L.marker([h.lat, h.lng], { icon: greenIcon(), title: h.name, alt: h.name }).addTo(map);
      marker.bindPopup(`
        <strong>${h.name}</strong><br>
        ${h.subregion}<br>
        <a href="/hotels/${h.slug}">View profile &rarr;</a>
      `);
    });

    // Ensure Leaflet recalculates container size after layout settles
    setTimeout(() => map.invalidateSize(), 100);
  }

  /* ── Init ── */
  if (document.querySelector('.hero input:checked') || (areaEl && areaEl.value) || (countryEl && countryEl.value) || (budgetEl && budgetEl.value)) render();

  // Map init — wait for Leaflet if loading async
  if (typeof L !== 'undefined') {
    initMap();
  } else {
    window.addEventListener('load', initMap);
  }

})();
