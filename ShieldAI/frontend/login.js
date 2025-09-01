// Generate random captcha
function generateCaptcha() {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; // Avoid confusing chars
  let captcha = "";
  for (let i = 0; i < 5; i++) {
    captcha += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  return captcha;
}

// Elements
const captchaText = document.getElementById("captcha-text");
const form = document.querySelector("form");

// Refresh captcha
function refreshCaptcha() {
  const newCaptcha = generateCaptcha();
  captchaText.textContent = newCaptcha;
  return newCaptcha;
}

// Initialize captcha
let currentCaptcha = refreshCaptcha();

// Refresh captcha on click
captchaText.addEventListener("click", () => {
  currentCaptcha = refreshCaptcha();
});

// Form validation
form.addEventListener("submit", async (e) => {
  e.preventDefault(); // stop form submit

  const userid = document.getElementById("userid").value.trim();
  const password = document.getElementById("password").value.trim();
  const role = document.getElementById("role").value;
  const captchaInput = document.getElementById("captcha").value.trim();

  if (!userid || !password || !role) {
    alert("⚠ Please fill all fields!");
    return;
  }

  if (captchaInput !== currentCaptcha) {
    alert("❌ Incorrect captcha! Please try again.");
    currentCaptcha = refreshCaptcha(); // regenerate captcha
    return;
  }

  try {
    // Call login API
    const response = await fetch('http://localhost:5000/api/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        email: userid,
        password: password,
        role: role
      })
    });

    const data = await response.json();

    if (response.ok && data.success) {
      // Store the authentication token (if provided)
      const authToken = data.user.user_id; // Assuming the token is in the 'token' field
      localStorage.setItem('authToken', authToken);

      // Redirect to the dashboard
      window.location.href = 'dashboard';
    } else {
      // Display an error message
      alert(`Login failed: ${data.error}`);
    }
  } catch (error) {
    console.error('Login error:', error);
    alert('Login failed: An unexpected error occurred.');
  }
  alert("✅ Login Successful");
  form.reset();
  currentCaptcha = refreshCaptcha();
});

document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');

    loginForm.addEventListener('submit', async (event) => {
        event.preventDefault();

        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;

        try {
            const response = await fetch('http://localhost:5000/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // Store the authentication token (if provided)
                const authToken = data.user.user_id; // Assuming the token is in the 'user_id' field
                localStorage.setItem('authToken', authToken);

                // Redirect to the dashboard
                window.location.href = 'dashboard';
            } else {
                // Display an error message
                alert(`Login failed: ${data.error}`);
            }
        } catch (error) {
            console.error('Login error:', error);
            alert(`Login failed: An unexpected error occurred: ${error.message}`);
        }
    });
});
