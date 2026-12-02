// Jivahar Cloud Database & Flask API Authentication Handler with Validation
const API_BASE_URL = (() => {
  if (typeof window !== 'undefined' && window.location) {
    const port = window.location.port;
    const protocol = window.location.protocol;
    const hostname = window.location.hostname || '127.0.0.1';

    // If opened directly on Flask server port 5000
    if (port === '5000') {
      return `${window.location.origin}/api`;
    }
    // If opened via Live Server (5500, 5501, 5502, etc.) or any non-5000 port or file:
    if (protocol === 'file:' || (port && port !== '5000')) {
      const apiHost = (hostname === 'localhost' || hostname === '127.0.0.1') ? '127.0.0.1' : hostname;
      return `http://${apiHost}:5000/api`;
    }
    if (window.location.origin && window.location.origin.startsWith('http')) {
      return `${window.location.origin}/api`;
    }
  }
  return 'http://127.0.0.1:5000/api';
})();

window.JivaharAuth = {

  logout() {
    localStorage.removeItem('jivahar_user');
    localStorage.removeItem('jivahar_token');
    window.location.href = 'index.html';
  },

  // Validate Password Complexity (Letter + Number + Special Character + Min 6 Chars)
  validatePassword(password) {
    const hasLetter = /[a-zA-Z]/.test(password);
    const hasNumber = /[0-9]/.test(password);
    const hasSpecialChar = /[ !@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/.test(password);
    const isMinLength = password.length >= 6;

    const errors = [];
    if (!hasLetter) errors.push('at least one letter (a-z)');
    if (!hasNumber) errors.push('at least one number (0-9)');
    if (!hasSpecialChar) errors.push('at least one special character (@#$%^&*)');
    if (!isMinLength) errors.push('minimum 6 characters');

    return {
      isValid: hasLetter && hasNumber && hasSpecialChar && isMinLength,
      errors: errors,
      message: errors.length > 0 ? `❌ Must contain ${errors.join(', ')}.` : '✓ Strong Password'
    };
  },
  
  validateConfirmPassword(password, confirmPassword) {
    const isValid = password === confirmPassword && confirmPassword.length > 0;
    return {
      isValid: isValid,
      message: isValid ? '✓ Passwords match' : '❌ Passwords do not match'
    };
  },

  // Validate Phone Number (10 Digits or Standard International Format)
  validatePhone(phone) {
    const cleanPhone = phone.replace(/[\s\-\(\)]/g, '');
    const phoneRegex = /^\+?[0-9]{10,14}$/;
    const isValid = phoneRegex.test(cleanPhone);

    return {
      isValid: isValid,
      message: isValid ? '✓ Valid Mobile Number' : '❌ Invalid Mobile! Must be a 10-digit number.'
    };
  },

  // Validate Email Address
  validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const isValid = emailRegex.test(email);
    return {
      isValid: isValid,
      message: isValid ? '✓ Valid Email Address' : '❌ Invalid Email format (e.g. name@domain.com)'
    };
  },

  // Validate Name (minimum 2 characters, supports names, organizations, punctuation)
  validateName(name) {
    if (!name || name.trim().length < 2) {
      return {
        isValid: false,
        message: '❌ Must be at least 2 characters long.'
      };
    }
    const nameRegex = /^[a-zA-Z0-9\s\.\-'\&,()]{2,80}$/;
    const isValid = nameRegex.test(name.trim());
    return {
      isValid: isValid,
      message: isValid ? '✓ Valid Name' : '❌ Name contains invalid characters.'
    };
  },
  
  showFieldError(inputEl, className, checkResult) {
    if (!inputEl) return;
    let errorContainer = inputEl.parentElement.parentElement.querySelector(`.${className}`);
    if (!errorContainer) {
      errorContainer = document.createElement('div');
      errorContainer.className = className;
      errorContainer.style.cssText = 'font-size: 11px; margin-top: 4px; font-weight: 700; transition: all 0.2s ease;';
      inputEl.parentElement.after(errorContainer);
    }
    
    if (checkResult.isValid) {
      errorContainer.style.color = '#00FF88';
      errorContainer.innerHTML = '<i class="fa-solid fa-circle-check"></i> ' + checkResult.message;
    } else {
      errorContainer.style.color = '#FF4D4D';
      errorContainer.innerHTML = '<i class="fa-solid fa-circle-xmark"></i> ' + checkResult.message;
    }
  },

  clearFieldError(inputEl, className) {
    if (!inputEl) return;
    let errorContainer = inputEl.parentElement.parentElement.querySelector(`.${className}`);
    if (errorContainer) {
      errorContainer.innerHTML = '';
    }
  },

  // Attach Real-Time Validation Listeners to Registration Inputs
  initRealtimeValidation() {
    const regForm = document.querySelector('#registerForm');
    if (!regForm) return;

    // Password
    regForm.querySelectorAll('input[type="password"]:not(.confirm-password-input)').forEach(input => {
      input.oninput = () => {
        const val = input.value;
        if (!val) { JivaharAuth.clearFieldError(input, 'password-validation-msg'); return; }
        JivaharAuth.showFieldError(input, 'password-validation-msg', JivaharAuth.validatePassword(val));
        
        const confirmInput = input.closest('form').querySelector('.confirm-password-input');
        if (confirmInput && confirmInput.value) {
            JivaharAuth.showFieldError(confirmInput, 'confirm-password-validation-msg', JivaharAuth.validateConfirmPassword(val, confirmInput.value));
        }
      };
    });
    
    // Confirm Password
    regForm.querySelectorAll('.confirm-password-input').forEach(input => {
      input.oninput = () => {
        const val = input.value;
        const passInput = input.closest('form').querySelector('input[type="password"]:not(.confirm-password-input)');
        const mainPass = passInput ? passInput.value : '';
        if (!val) { JivaharAuth.clearFieldError(input, 'confirm-password-validation-msg'); return; }
        JivaharAuth.showFieldError(input, 'confirm-password-validation-msg', JivaharAuth.validateConfirmPassword(mainPass, val));
      };
    });

    // Phone
    regForm.querySelectorAll('input[type="tel"]').forEach(input => {
      input.oninput = () => {
        const val = input.value.trim();
        if (!val) { JivaharAuth.clearFieldError(input, 'phone-validation-msg'); return; }
        JivaharAuth.showFieldError(input, 'phone-validation-msg', JivaharAuth.validatePhone(val));
      };
    });
    
    // Name & Text inputs
    regForm.querySelectorAll('input[type="text"]').forEach(input => {
      input.oninput = () => {
        const val = input.value.trim();
        if (!val) { JivaharAuth.clearFieldError(input, 'name-validation-msg'); return; }
        JivaharAuth.showFieldError(input, 'name-validation-msg', JivaharAuth.validateName(val));
      };
    });
    
    // Email
    regForm.querySelectorAll('input[type="email"]').forEach(input => {
      input.oninput = () => {
        const val = input.value.trim();
        if (!val) { JivaharAuth.clearFieldError(input, 'email-validation-msg'); return; }
        JivaharAuth.showFieldError(input, 'email-validation-msg', JivaharAuth.validateEmail(val));
      };
    });
  },

  getDashboardForRole(roleName) {
    const role = (roleName || '').toLowerCase();
    if (role.includes('donor')) return 'donor.html';
    if (role.includes('ngo')) return 'ngo.html';
    if (role.includes('volunteer')) return 'volunteer.html';
    if (role.includes('admin')) return 'admin.html';
    if (role.includes('manufacturer') || role.includes('industry')) return 'manufacturer.html';
    return 'donor.html';
  },

  // Handle Login Submission
  async handleLogin(event, roleName) {
    if (event) event.preventDefault();

    const form = event ? event.target : document.querySelector('#loginForm');
    if (!form) return;

    const emailInput = form.querySelector('#loginEmail') || form.querySelector('input[type="email"]');
    const passwordInput = form.querySelector('#loginPassword') || form.querySelector('input[type="password"]');
    const submitBtn = form.querySelector('button[type="submit"]');

    if (!emailInput || !passwordInput) return;

    const email = emailInput.value.trim();
    const password = passwordInput.value.trim();

    if (!email || !password) {
      alert('Please fill in both Email and Password fields.');
      return;
    }

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Authenticating...';
    }

    const targetDashboard = JivaharAuth.getDashboardForRole(roleName);

    try {
      const response = await fetch(`${API_BASE_URL}/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          email, password, role: roleName
        })
      });

      const data = await response.json();

      if (response.ok && data.success) {
        localStorage.setItem('jivahar_user', JSON.stringify(data.user));
        if (data.user && data.user.donor_type) localStorage.setItem('donorType', data.user.donor_type);
        alert(`✅ ${data.message}\nRole: ${(data.user.role || roleName).toUpperCase()}\nEmail: ${data.user.email}`);
        const userDashboard = JivaharAuth.getDashboardForRole(data.user.role || roleName);
        window.location.href = userDashboard;
      } else {
        alert(`❌ Authentication Failed:\n${data.message || 'Invalid credentials'}`);
      }
    } catch (err) {
      console.error('Backend login connection error:', err);
      alert(`❌ Connection Error:\nCould not reach the Jivahar backend server at ${API_BASE_URL}.\n\nPlease ensure your Flask server (python app.py) is running on port 5000 and MongoDB is active.`);
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<i class="fa-solid fa-arrow-right-to-bracket"></i> Login';
      }
    }
  },

  // Handle Registration Submission
  async handleRegister(event, roleName) {
    if (event) event.preventDefault();

    const form = event ? event.target : document.querySelector('#registerForm');
    if (!form) return;

    const submitBtn = form.querySelector('button[type="submit"]') || form.querySelector('#regSubmitBtn');
    
    // Explicit ID-based extraction
    const nameInput = form.querySelector('#regName') || form.querySelector('input[type="text"]');
    const emailInput = form.querySelector('#regEmail') || form.querySelector('input[type="email"]');
    const phoneInput = form.querySelector('#regPhone') || form.querySelector('input[type="tel"]');
    const passInput = form.querySelector('#regPassword') || form.querySelector('input[type="password"]:not(.confirm-password-input)');
    const confirmPassInput = form.querySelector('#regConfirmPassword') || form.querySelector('.confirm-password-input');

    const name = nameInput ? nameInput.value.trim() : '';
    const email = emailInput ? emailInput.value.trim() : '';
    const phone = phoneInput ? phoneInput.value.trim() : '';
    const password = passInput ? passInput.value : '';
    const confirmPassword = confirmPassInput ? confirmPassInput.value : '';

    const donorTypeSelect = form.querySelector('#donorType') || form.querySelector('select[name="donor_type"]');
    const donorType = donorTypeSelect ? donorTypeSelect.value.trim() : '';

    if (roleName.toLowerCase() === 'donor' && donorTypeSelect && !donorType) {
      alert('Please choose your donor category (Individual Donor or Organisation).');
      donorTypeSelect.focus();
      return;
    }

    if (!email || !password || (nameInput && !name)) {
      alert('Please fill in all required registration fields.');
      return;
    }
    
    let allValid = true;

    // Name Validation
    if (nameInput) {
      const nameCheck = JivaharAuth.validateName(name);
      JivaharAuth.showFieldError(nameInput, 'name-validation-msg', nameCheck);
      if (!nameCheck.isValid) allValid = false;
    }

    // Email Validation
    if (emailInput) {
      const emailCheck = JivaharAuth.validateEmail(email);
      JivaharAuth.showFieldError(emailInput, 'email-validation-msg', emailCheck);
      if (!emailCheck.isValid) allValid = false;
    }

    // Phone Number Validation
    if (phoneInput && phone) {
      const phoneCheck = JivaharAuth.validatePhone(phone);
      JivaharAuth.showFieldError(phoneInput, 'phone-validation-msg', phoneCheck);
      if (!phoneCheck.isValid) allValid = false;
    }

    // Password Complexity Validation
    if (passInput) {
      const passCheck = JivaharAuth.validatePassword(password);
      JivaharAuth.showFieldError(passInput, 'password-validation-msg', passCheck);
      if (!passCheck.isValid) allValid = false;
    }
    
    // Confirm Password Validation
    if (confirmPassInput) {
        const confirmCheck = JivaharAuth.validateConfirmPassword(password, confirmPassword);
        JivaharAuth.showFieldError(confirmPassInput, 'confirm-password-validation-msg', confirmCheck);
        if (!confirmCheck.isValid) allValid = false;
    }
    
    if (!allValid) {
        const firstInvalid = form.querySelector('.fa-circle-xmark');
        if (firstInvalid) {
             const parentInput = firstInvalid.parentElement.parentElement.querySelector('input');
             if (parentInput) parentInput.focus();
        }
        return;
    }

    // Start loading state
    const originalBtnHTML = submitBtn ? submitBtn.innerHTML : '';
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Registering...';
    }

    const payload = {
      email, password, phone, role: roleName, name, donor_type: donorType
    };

    // Role-specific extras
    const darpanInput = form.querySelector('#regDarpan');
    if (darpanInput) payload.darpan_id = darpanInput.value.trim();

    const contactPersonInput = form.querySelector('#regContactPerson');
    if (contactPersonInput) payload.contact_person = contactPersonInput.value.trim();

    const vehicleSelect = form.querySelector('#regVehicle');
    if (vehicleSelect) payload.vehicle_type = vehicleSelect.value;

    const ngoSelect = form.querySelector('#regNgoId');
    if (ngoSelect) {
      payload.selected_ngo_id = (ngoSelect.value || '').trim();
      const selectedOpt = ngoSelect.options[ngoSelect.selectedIndex];
      if (selectedOpt && selectedOpt.value) {
        payload.selected_ngo_name = selectedOpt.getAttribute('data-name') || selectedOpt.text.replace(/^[🏢\s]+/, '').split('(')[0].trim();
      }
    }

    // Validate Mandatory NGO selection for Volunteers
    if (roleName.toLowerCase() === 'volunteer' && (!payload.selected_ngo_id || payload.selected_ngo_id === '')) {
      alert('⚠️ Selection Required: Please choose the registered NGO partner you wish to work with.');
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnHTML || '<i class="fa-solid fa-user-plus"></i> Complete Registration';
      }
      if (ngoSelect) ngoSelect.focus();
      return;
    }

    const gstInput = form.querySelector('#regGst');
    if (gstInput) payload.gst_fssai = gstInput.value.trim();

    const categorySelect = form.querySelector('#regCategory');
    if (categorySelect) payload.inventory_category = categorySelect.value;

    try {
      const response = await fetch(`${API_BASE_URL}/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      const data = await response.json();
      const targetDashboard = JivaharAuth.getDashboardForRole(roleName);

      if (response.ok && data.success) {
        if (roleName.toLowerCase() === 'ngo' && !data.user.approved) {
          alert(`🎉 NGO Registration Submitted Successfully!\n\nYour NGO application for '${data.user.name}' has been registered in the database.\n\nThe Admin Command Center has been notified to review and approve your account.`);
          if (typeof switchFormTab === 'function') {
            switchFormTab('login');
          } else {
            window.location.href = 'login.html?role=ngo';
          }
        } else {
          localStorage.setItem('jivahar_user', JSON.stringify(data.user));
          if (data.user && data.user.donor_type) localStorage.setItem('donorType', data.user.donor_type);
          alert(`🎉 ${data.message}\nRedirecting to your ${roleName.toUpperCase()} Dashboard...`);
          window.location.href = targetDashboard;
        }
      } else {
        alert(`❌ Registration Error:\n${data.message || 'Registration failed'}`);
      }
    } catch (err) {
      console.error('Backend registration connection error:', err);
      alert(`❌ Connection Error:\nCould not reach the Jivahar backend server at ${API_BASE_URL}.\n\nPlease ensure your Flask backend server is running:\n  Run 'python app.py' (or double-click run.bat)\n  and verify MongoDB service is active.`);
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnHTML || '<i class="fa-solid fa-user-plus"></i> Complete Registration';
      }
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('form').forEach(form => form.reset());
  JivaharAuth.initRealtimeValidation();
});

window.nextStep = function(btn) {
    const form = btn.closest('form');
    const step1 = form.querySelector('.step-1') || document.getElementById('regStep1');
    const step2 = form.querySelector('.step-2') || document.getElementById('regStep2');
    const inputs = step1.querySelectorAll('input[required], select[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        const val = input.value.trim();
        if (!val) {
            isValid = false;
            input.style.borderColor = '#FF4D4D';
        } else {
            input.style.borderColor = 'rgba(255, 255, 255, 0.22)';
        }
        
        // Trigger validation check if value exists
        if (input.type === 'email' && val) {
            const check = JivaharAuth.validateEmail(val);
            JivaharAuth.showFieldError(input, 'email-validation-msg', check);
            if (!check.isValid) isValid = false;
        }
        if (input.type === 'tel' && val) {
            const check = JivaharAuth.validatePhone(val);
            JivaharAuth.showFieldError(input, 'phone-validation-msg', check);
            if (!check.isValid) isValid = false;
        }
        if (input.type === 'text' && val && input.id === 'regName') {
            const check = JivaharAuth.validateName(val);
            JivaharAuth.showFieldError(input, 'name-validation-msg', check);
            if (!check.isValid) isValid = false;
        }
    });
    
    const errorMsgs = step1.querySelectorAll('div[class$="-validation-msg"]');
    errorMsgs.forEach(msg => {
        if (msg.innerHTML.includes('fa-circle-xmark') || msg.innerHTML.includes('❌')) {
            isValid = false;
        }
    });
    
    if (isValid) {
        step1.style.display = 'none';
        step2.style.display = 'block';
    } else {
        alert('Please complete all required fields with valid details.');
    }
};

window.prevStep = function(btn) {
    const form = btn.closest('form');
    const step1 = form.querySelector('.step-1') || document.getElementById('regStep1');
    const step2 = form.querySelector('.step-2') || document.getElementById('regStep2');
    step2.style.display = 'none';
    step1.style.display = 'block';
};
