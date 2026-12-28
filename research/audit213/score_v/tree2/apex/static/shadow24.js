// Loaded by the local gateway only. Saved reports are self-contained snapshots.
(() => {
  const message = document.createElement('small');
  byId('refresh').before(message);
  const active = () => ['Tracking', 'Starting'].includes(byId('status').textContent);
  const schedule = () => {
    if (active()) setTimeout(refresh, 5000);
    else message.textContent = 'Final snapshot';
  };
  async function refresh() {
    if (document.hidden) return schedule();
    try {
      const response = await fetch('/shadow-24', {
        cache: 'no-store', mode: 'same-origin', signal: AbortSignal.timeout(4000)
      });
      if (!response.ok) throw new Error();
      const fragment = new DOMParser().parseFromString(await response.text(), 'text/html');
      const next = fragment.querySelector('table');
      const ids = ['summary', 'status', 'period'];
      if (!next || ids.some(id => !fragment.getElementById(id))) throw new Error();
      for (const id of ids) byId(id).replaceWith(fragment.getElementById(id));
      for (const pair of pairs) pair.remove();
      pairs.length = 0;
      pairs.push(...Array.from(next.tBodies));
      byId('empty').textContent = fragment.getElementById('empty').textContent;
      update();
      checkAge();
      message.textContent = 'Updates every 5 s';
    } catch {
      message.textContent = 'Refresh failed · showing the last snapshot';
    }
    schedule();
  }
  message.textContent = 'Updates every 5 s';
  schedule();
})();
