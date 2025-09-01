let currentOtp = null;
let captchaAnswer = null;

function randInt(min, max) { return Math.floor(Math.random() * (max - min + 1)) + min; }

function requestOtp() {
  const govtid = document.getElementById('govtid').value.trim();
  const userid = document.getElementById('userid').value.trim();
  const msg = document.getElementById('message');

  if (!userid || !govtid) {
    msg.textContent = 'Please enter User ID and Government ID first.';
    return;
  }

  currentOtp = String(randInt(100000, 999999));
  console.log('Simulated OTP (demo only):', currentOtp);
  msg.textContent = 'OTP sent (simulated). Check console for demo OTP.';
  document.getElementById('otp').value = '';
}

function verifyOtp() {
  const entered = document.getElementById('otp').value.trim();
  const msg = document.getElementById('message');

  if (!currentOtp) {
    msg.textContent = 'Please request an OTP first.';
    return;
  }

  if (entered === currentOtp) {
    const pwd = 'Cx-' + randInt(1000,9999) + '-' + Math.random().toString(36).slice(-4);
    document.getElementById('password').value = pwd;
    document.getElementById('passwordRow').style.display = 'flex';
    msg.textContent = 'OTP verified. Password generated.';
    msg.classList.add('success');
  } else {
    msg.textContent = 'Invalid OTP. Please try again.';
  }
}

function generateCaptcha() {
  const a = randInt(2,12);
  const b = randInt(2,12);
  captchaAnswer = a + b;
  document.getElementById('captchaText').textContent = `${a} + ${b} = ?`;
  document.getElementById('captchaInput').value = '';
}

function handleSubmit(e) {
  e.preventDefault();
  const msg = document.getElementById('message');
  msg.classList.remove('success');

  const userid = document.getElementById('userid').value.trim();
  const role = document.getElementById('role').value;
  const captchaVal = document.getElementById('captchaInput').value.trim();

  if (!userid || !role) { msg.textContent = 'Please fill required fields.'; return; }
  if (String(captchaAnswer) !== captchaVal) { msg.textContent = 'Captcha incorrect. Please try again.'; generateCaptcha(); return; }
  if (!document.getElementById('password').value) { msg.textContent = 'Please generate and verify OTP to create password.'; return; }

  msg.textContent = `SignUp successful for ${userid} as ${role}. (Demo — no server auth performed)`;
  msg.classList.add('success');
}

function resetForm() {
  document.getElementById('SignUpForm').reset();
  document.getElementById('passwordRow').style.display='none';
  currentOtp = null; captchaAnswer = null;
  document.getElementById('message').textContent='';
  generateCaptcha();
}

document.addEventListener('DOMContentLoaded', () => {
    const signupForm = document.getElementById('signupForm');
    const requestOtpButton = document.getElementById('requestOtp');

    requestOtpButton.addEventListener('click', async () => {
        const email = document.getElementById('email').value;

        try {
            const response = await fetch('http://localhost:5000/api/auth/request-otp', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                alert('OTP sent successfully. Check console for demo OTP.');
            } else {
                alert(`Failed to request OTP: ${data.error}`);
            }
        } catch (error) {
            console.error('OTP request error:', error);
            alert(`Failed to request OTP: An unexpected error occurred: ${error.message}`);
        }
    });

    signupForm.addEventListener('submit', async (event) => {
        event.preventDefault();

        const name = document.getElementById('name').value;
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const mobile = document.getElementById('mobile').value;
        const govid = document.getElementById('govtid').value;
        const role = document.getElementById('role').value;
        const otp = document.getElementById('otp').value;

        try {
            const response = await fetch('http://localhost:5000/api/auth/register-with-otp', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ name, email, password, mobile, govid, role, otp })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                alert('Signup successful!');
                window.location.href = 'login';
            } else {
                alert(`Signup failed: ${data.error}`);
            }
        } catch (error) {
            console.error('Signup error:', error);
            alert(`Signup failed: An unexpected error occurred: ${error.message}`);
        }
    });

    generateCaptcha();
    window.requestOtp = requestOtp;
    window.verifyOtp = verifyOtp;
    window.handleSubmit = handleSubmit;
    window.resetForm = resetForm;
});
