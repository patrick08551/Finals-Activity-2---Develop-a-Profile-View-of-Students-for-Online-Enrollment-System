(() => {
  const form = document.querySelector('.auth-form');
  if (!form) return;
  form.querySelectorAll('.password-toggle').forEach(button => {
    button.hidden = false;
    const input = document.getElementById(button.getAttribute('aria-controls'));
    const label = button.getAttribute('aria-label').replace(/^Show /, '');
    button.addEventListener('click', () => {
      const visible = input.type === 'password';
      input.type = visible ? 'text' : 'password';
      button.setAttribute('aria-pressed', String(visible));
      button.setAttribute('aria-label', `${visible ? 'Hide' : 'Show'} ${label}`);
    });
  });
  form.querySelector('[data-error-summary]')?.focus();
  const password = form.elements.password1, confirmation = form.elements.password2;
  if (!password || !confirmation) return;
  const rules = [...form.querySelectorAll('.password-requirements li')];
  const status = form.querySelector('[data-validation-status]');
  const match = form.querySelector('[data-match-status]');
  let timer, controller, revision = 0;
  function updateMatch() {
    const matches = Boolean(confirmation.value) && password.value === confirmation.value;
    match.textContent = confirmation.value ? (matches ? '✓ Passwords match' : 'Passwords do not match yet') : '';
    match.classList.toggle('satisfied', matches);
  }
  function update() {
    const current = ++revision;
    clearTimeout(timer);
    controller?.abort();
    rules.forEach(rule => {
      rule.classList.remove('satisfied');
      rule.querySelector('.rule-icon').textContent = '○';
      rule.querySelector('[data-state]').textContent = 'Not checked';
    });
    updateMatch();
    status.textContent = password.value ? 'Checking requirements…' : '';
    if (!password.value) return;
    timer = setTimeout(async () => {
      controller = new AbortController();
      try {
        const response = await fetch(form.dataset.passwordCheck, {
          method: 'POST', signal: controller.signal, credentials: 'same-origin',
          headers: {'X-CSRFToken': form.elements.csrfmiddlewaretoken.value},
          body: new URLSearchParams({password: password.value, username: form.elements.username.value})
        });
        if (!response.ok) throw new Error('Validation unavailable');
        const data = await response.json();
        if (current !== revision) return;
        data.checks.forEach((check, index) => {
          const rule = rules[index];
          if (!rule) return;
          rule.classList.toggle('satisfied', check.valid);
          rule.querySelector('.rule-icon').textContent = check.valid ? '✓' : '○';
          rule.querySelector('[data-label]').textContent = check.label;
          rule.querySelector('[data-state]').textContent = check.valid ? 'Satisfied' : 'Not satisfied';
        });
        status.textContent = data.checks.every(check => check.valid) ? 'All password requirements met.' : 'Keep going — meet each requirement above.';
      } catch (error) {
        if (error.name !== 'AbortError' && current === revision) status.textContent = 'Live check unavailable. Your password will be checked when you submit.';
      }
    }, 350);
  }
  password.addEventListener('input', update);
  form.elements.username.addEventListener('input', update);
  confirmation.addEventListener('input', updateMatch);
  update();
})();
