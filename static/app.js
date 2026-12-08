document.addEventListener("DOMContentLoaded", () => {
  const today = document.getElementById("today");
  if (today) today.textContent = new Date().toLocaleDateString(undefined, {weekday:"long", month:"long", day:"numeric", year:"numeric"});
  document.querySelectorAll('input[type="date"]').forEach(el => {
    if (!el.min) el.min = new Date().toISOString().slice(0,10);
  });
  document.querySelectorAll("form").forEach(form => {
    form.addEventListener("submit", () => {
      const btn = form.querySelector('button[type="submit"],button:not([type])');
      if (btn && !btn.dataset.noLoading) { btn.dataset.original = btn.innerHTML; btn.innerHTML = "Working…"; btn.disabled = true; }
    });
  });
});
