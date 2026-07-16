document.addEventListener('DOMContentLoaded', () => {
  // DOM Elements
  const displayExpression = document.getElementById('display-expression');
  const displayResult = document.getElementById('display-result');
  const expressionContainer = document.getElementById('expression-container');
  const resultContainer = document.getElementById('result-container');
  const copyBtn = document.getElementById('copy-btn');
  const copyToast = document.getElementById('copy-toast');
  const themeToggle = document.getElementById('theme-toggle');
  const moonIcon = document.getElementById('moon-icon');
  const historyToggleBtn = document.getElementById('history-toggle-btn');
  const historyPanel = document.getElementById('history-panel');
  const closeHistoryBtn = document.getElementById('close-history-btn');
  const historyList = document.getElementById('history-list');
  const clearHistoryBtn = document.getElementById('clear-history-btn');
  const calcButtons = document.querySelectorAll('.calc-btn');

  // SVG Icons for Light/Dark Mode Toggle
  const sunIconSVG = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2.25a.75.75 0 01.75.75v2.25a.75.75 0 01-1.5 0V3a.75.75 0 01.75-.75zM6.16 3.56a.75.75 0 011.06 0l1.59 1.59a.75.75 0 11-1.06 1.06L6.16 4.62a.75.75 0 010-1.06zm11.68 0a.75.75 0 010 1.06l-1.59 1.59a.75.75 0 11-1.06-1.06l1.59-1.59a.75.75 0 011.06 0zM12 5.25a6.75 6.75 0 100 13.5 6.75 6.75 0 000-13.5zM3 12a.75.75 0 01.75-.75h2.25a.75.75 0 010 1.5H3.75A.75.75 0 013 12zm15 0a.75.75 0 01.75-.75h2.25a.75.75 0 010 1.5h-2.25A.75.75 0 0118 12zM6.16 18.28a.75.75 0 010 1.06l-1.59 1.59a.75.75 0 11-1.06-1.06l1.59-1.59a.75.75 0 011.06 0zm11.68 0a.75.75 0 011.06 0l1.59 1.59a.75.75 0 11-1.06 1.06l-1.59-1.59a.75.75 0 010-1.06zM12 18.75a.75.75 0 01.75.75V21a.75.75 0 01-1.5 0v-1.5a.75.75 0 01.75-.75z" />
    </svg>
  `;
  const moonIconSVG = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor">
      <path d="M21.752 15.002A9.718 9.718 0 0118 15.75c-5.385 0-9.75-4.365-9.75-9.75 0-1.33.266-2.597.748-3.752A9.753 9.753 0 003 11.25C3 16.635 7.365 21 12.75 21a9.753 9.753 0 009.002-5.998z" />
    </svg>
  `;

  // Application State
  let expression = '';
  let result = '0';
  let isCalculated = false;
  let history = JSON.parse(localStorage.getItem('calc_history')) || [];

  // Theme configuration
  const savedTheme = localStorage.getItem('calc_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  // Initialize
  renderHistory();

  // Button Event Listeners
  calcButtons.forEach(btn => {
    btn.addEventListener('click', (e) => {
      createRipple(e);
      
      const val = btn.getAttribute('data-val');
      const action = btn.getAttribute('data-action');
      
      if (val) {
        handleInput(val);
      } else if (action) {
        handleAction(action);
      }
    });
  });

  // Keyboard Support
  document.addEventListener('keydown', (e) => {
    let key = e.key;

    // Normalizing keys
    if (key >= '0' && key <= '9') {
      handleInput(key);
      animateButtonByVal(key);
    } else if (key === '.') {
      handleInput('.');
      animateButtonByVal('.');
    } else if (key === '+') {
      handleInput('+');
      animateButtonByVal('+');
    } else if (key === '-') {
      handleInput('−');
      animateButtonByVal('−');
    } else if (key === '*') {
      handleInput('×');
      animateButtonByVal('×');
    } else if (key === '/') {
      e.preventDefault();
      handleInput('÷');
      animateButtonByVal('÷');
    } else if (key === '%') {
      handleInput('%');
      animateButtonByVal('%');
    } else if (key === 'Enter' || key === '=') {
      e.preventDefault();
      handleAction('calculate');
      animateButtonByAction('calculate');
    } else if (key === 'Backspace') {
      handleAction('backspace');
      animateButtonByAction('backspace');
    } else if (key === 'Escape') {
      handleAction('clear');
      animateButtonByAction('clear');
    }
  });

  // Handle number/decimal/operator inputs
  function handleInput(val) {
    const operators = ['+', '−', '×', '÷', '%'];

    // If result was just calculated, start fresh or continue with operator
    if (isCalculated) {
      if (operators.includes(val)) {
        expression = result;
      } else {
        expression = '';
      }
      isCalculated = false;
    }

    const lastChar = expression.slice(-1);

    // Prevent decimal point issues (duplicate in same number)
    if (val === '.') {
      if (lastChar === '.' || expression === '') {
        if (expression === '') expression = '0.';
        updateDisplay();
        return;
      }
      // Check if last number segment already has a decimal
      const segments = expression.split(/[\+\−\×\÷\%]/);
      const currentSegment = segments[segments.length - 1];
      if (currentSegment.includes('.')) {
        return;
      }
    }

    // Prevent invalid consecutive operators
    if (operators.includes(val)) {
      if (expression === '') {
        if (val === '−') {
          expression = '−'; // Allow negative prefix at start
        } else {
          return; // Ignore other operators at start
        }
      } else if (operators.includes(lastChar)) {
        // If last character is an operator, replace it (unless negative sign is starting a number)
        if (val === '−' && (lastChar === '×' || lastChar === '÷' || lastChar === '+')) {
          expression += val; // Allow expression like 5 * -2
        } else {
          // Replace last operator
          // If we had double operators (e.g. *-), replace both or just replace the primary one
          if (operators.includes(expression.slice(-2, -1)) && lastChar === '−') {
            expression = expression.slice(0, -2) + val;
          } else {
            expression = expression.slice(0, -1) + val;
          }
        }
      } else {
        expression += val;
      }
    } else {
      // Normal numbers
      expression += val;
    }

    updateDisplay();
  }

  // Handle special button actions
  function handleAction(action) {
    switch (action) {
      case 'clear':
        expression = '';
        result = '0';
        isCalculated = false;
        updateDisplay();
        break;

      case 'backspace':
        if (isCalculated) {
          expression = '';
          isCalculated = false;
        } else {
          expression = expression.slice(0, -1);
        }
        updateDisplay();
        break;

      case 'calculate':
        if (expression !== '') {
          calculateResult();
        }
        break;
    }
  }

  // Safely evaluate current expression
  function calculateResult() {
    let cleanExpression = expression
      .replace(/×/g, '*')
      .replace(/÷/g, '/')
      .replace(/−/g, '-');

    // Handle percentage conversion: e.g. "80%" -> "80/100"
    // Regex matches numbers followed by '%'
    cleanExpression = cleanExpression.replace(/(\d+(\.\d+)?)\%/g, '($1/100)');

    try {
      // Basic safety check: only allow digits, mathematical operations, decimals, parentheses
      if (/[^0-9\+\-\*\/\.\(\)\s]/.test(cleanExpression)) {
        throw new Error('Invalid characters');
      }

      // Handle division by zero check
      if (/\/0(?!\.\d)/.test(cleanExpression)) {
        throw new Error('Division by zero');
      }

      // Safe evaluation using Function constructor (better than direct eval)
      let calculatedValue = new Function(`return (${cleanExpression})`)();

      if (calculatedValue === undefined || isNaN(calculatedValue)) {
        throw new Error('Calculation error');
      }

      // Format result: limit decimal places, prevent huge numbers breaking UI
      if (!Number.isInteger(calculatedValue)) {
        // Precision control: round floating points nicely
        calculatedValue = parseFloat(calculatedValue.toFixed(8));
      }

      result = calculatedValue.toString();
      
      // Save to History
      addHistoryItem(expression, result);
      
      isCalculated = true;
    } catch (err) {
      result = 'Error';
      isCalculated = true;
    }

    updateDisplay(true);
  }

  // Display Updates and Scrolling
  function updateDisplay(showFinalResult = false) {
    displayExpression.textContent = expression;
    
    if (showFinalResult) {
      displayResult.textContent = result;
      // Adjust text size based on result length
      if (result.length > 9) {
        displayResult.style.fontSize = '1.8rem';
      } else {
        displayResult.style.fontSize = '2.8rem';
      }
    } else {
      displayResult.textContent = '0';
      displayResult.style.fontSize = '2.8rem';
    }

    // Auto scroll displaying containers to the right if expression is long
    expressionContainer.scrollLeft = expressionContainer.scrollWidth;
    resultContainer.scrollLeft = resultContainer.scrollWidth;
  }

  // Copy to Clipboard
  copyBtn.addEventListener('click', () => {
    const textToCopy = isCalculated ? result : expression || '0';
    
    navigator.clipboard.writeText(textToCopy).then(() => {
      copyToast.classList.add('show');
      setTimeout(() => {
        copyToast.classList.remove('show');
      }, 1500);
    }).catch(err => {
      console.error('Failed to copy to clipboard', err);
    });
  });

  // History functionality
  function addHistoryItem(exp, res) {
    if (res === 'Error') return;
    
    // Prevent duplicate successive history items
    if (history.length > 0 && history[0].expression === exp) return;

    history.unshift({ expression: exp, result: res });
    
    // Limit history list size to 20 items
    if (history.length > 20) {
      history.pop();
    }
    
    localStorage.setItem('calc_history', JSON.stringify(history));
    renderHistory();
  }

  function renderHistory() {
    historyList.innerHTML = '';
    
    if (history.length === 0) {
      historyList.innerHTML = `
        <div class="empty-history">
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="10"></circle>
            <polyline points="12 6 12 12 16 14"></polyline>
          </svg>
          <p>No history yet</p>
        </div>
      `;
      return;
    }

    history.forEach((item, index) => {
      const div = document.createElement('div');
      div.className = 'history-item';
      div.setAttribute('tabindex', '0');
      div.innerHTML = `
        <span class="history-item-exp">${item.expression}</span>
        <span class="history-item-res">${item.result}</span>
      `;
      
      // Load selected history item to calculator
      const loadHistory = () => {
        expression = item.expression;
        result = item.result;
        isCalculated = true;
        updateDisplay(true);
        historyPanel.classList.remove('open');
      };
      
      div.addEventListener('click', loadHistory);
      div.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') loadHistory();
      });

      historyList.appendChild(div);
    });
  }

  // Clear History
  clearHistoryBtn.addEventListener('click', () => {
    history = [];
    localStorage.removeItem('calc_history');
    renderHistory();
  });

  // History Panel Toggles
  historyToggleBtn.addEventListener('click', () => {
    historyPanel.classList.add('open');
  });

  closeHistoryBtn.addEventListener('click', () => {
    historyPanel.classList.remove('open');
  });

  // Dark/Light Theme Switching
  themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('calc_theme', newTheme);
    updateThemeIcon(newTheme);
  });

  function updateThemeIcon(theme) {
    const thumb = themeToggle.querySelector('.theme-switch-thumb');
    if (theme === 'dark') {
      thumb.innerHTML = moonIconSVG;
    } else {
      thumb.innerHTML = sunIconSVG;
    }
  }

  // Button click ripple effect creation
  function createRipple(event) {
    const button = event.currentTarget;
    const circle = document.createElement('span');
    const diameter = Math.max(button.clientWidth, button.clientHeight);
    const radius = diameter / 2;

    const rect = button.getBoundingClientRect();
    
    circle.style.width = circle.style.height = `${diameter}px`;
    circle.style.left = `${event.clientX - rect.left - radius}px`;
    circle.style.top = `${event.clientY - rect.top - radius}px`;
    circle.classList.add('ripple');

    const prevRipple = button.getElementsByClassName('ripple')[0];
    if (prevRipple) {
      prevRipple.remove();
    }

    button.appendChild(circle);
  }

  // Keyboard action helpers for visual button press effects
  function animateButtonByVal(val) {
    const btn = Array.from(calcButtons).find(b => b.getAttribute('data-val') === val);
    triggerButtonAnimation(btn);
  }

  function animateButtonByAction(action) {
    const btn = Array.from(calcButtons).find(b => b.getAttribute('data-action') === action);
    triggerButtonAnimation(btn);
  }

  function triggerButtonAnimation(btn) {
    if (!btn) return;
    btn.classList.add('active');
    btn.style.transform = 'scale(0.95)';
    setTimeout(() => {
      btn.classList.remove('active');
      btn.style.transform = '';
    }, 100);
  }
});
