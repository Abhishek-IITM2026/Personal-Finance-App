<template>
  <main class="auth-shell">
    <section class="brand-panel">
      <div class="brand-mark">FT</div>
      <p class="eyebrow">Personal Finance Dashboard</p>
      <h1>FinTrack AI</h1>
      <p class="lead">
        A cinematic money workspace for budgets, goals, recurring cashflow, scenario planning, and AI-style recommendations.
      </p>

      <div class="preview-board" aria-label="Dashboard preview">
        <div class="preview-row">
          <span>Finance health</span>
          <strong>91/100</strong>
        </div>
        <div class="preview-meter">
          <span style="width: 91%"></span>
        </div>
        <div class="preview-grid">
          <div>
            <small>Budget pulse</small>
            <strong>Safe</strong>
          </div>
          <div>
            <small>Goal vault</small>
            <strong>32%</strong>
          </div>
        </div>
        <div class="feature-strip">
          <span>Budgets</span>
          <span>Goals</span>
          <span>Recurring</span>
          <span>AI Coach</span>
        </div>
      </div>
    </section>

    <section class="auth-card">
      <div class="mode-switch" role="tablist" aria-label="Authentication mode">
        <button :class="{ active: mode === 'login' }" @click="mode = 'login'">Login</button>
        <button :class="{ active: mode === 'register' }" @click="mode = 'register'">Register</button>
      </div>

      <h2>{{ mode === 'login' ? 'Welcome back' : 'Create your account' }}</h2>
      <p class="subtle">{{ mode === 'login' ? 'Use your access token-backed account.' : 'Start with a secure finance workspace.' }}</p>

      <form @submit.prevent="submit">
        <label v-if="mode === 'register'">
          Name
          <input v-model.trim="form.name" autocomplete="name" placeholder="Aarav Sharma" />
        </label>
        <label>
          Email
          <input v-model.trim="form.email" type="email" autocomplete="email" placeholder="you@example.com" />
        </label>
        <label>
          Password
          <input v-model="form.password" type="password" autocomplete="current-password" placeholder="Minimum 6 characters" />
        </label>

        <p v-if="message" class="message">{{ message }}</p>
        <button class="primary-btn" type="submit" :disabled="loading">
          {{ loading ? 'Please wait...' : mode === 'login' ? 'Login securely' : 'Create account' }}
        </button>
      </form>
    </section>
  </main>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      mode: 'login',
      loading: false,
      message: '',
      form: {
        name: '',
        email: '',
        password: ''
      }
    }
  },
  methods: {
    async submit() {
      this.loading = true
      this.message = ''

      try {
        const endpoint = this.mode === 'login' ? '/auth/login' : '/auth/register'
        const payload = this.mode === 'login'
          ? { email: this.form.email, password: this.form.password }
          : this.form
        const { data } = await api.post(endpoint, payload)

        localStorage.setItem('token', data.token)
        localStorage.setItem('user', JSON.stringify(data.user))
        this.$router.push('/dashboard')
      } catch (error) {
        this.message = error.response?.data?.message || 'Something went wrong. Try again.'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.auth-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(380px, 0.9fr);
  background:
    linear-gradient(135deg, rgba(12, 19, 33, 0.9), rgba(12, 19, 33, 0.62)),
    url("https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=1600&q=80");
  background-size: cover;
  background-position: center;
  color: #ffffff;
}

.brand-panel {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 7vw;
}

.brand-mark {
  width: 54px;
  height: 54px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #12b886;
  color: #082018;
  font-weight: 900;
  letter-spacing: 0;
}

.eyebrow {
  margin: 32px 0 8px;
  color: #8ee6c3;
  font-weight: 700;
  text-transform: uppercase;
  font-size: 0.78rem;
}

h1 {
  max-width: 680px;
  margin: 0;
  font-size: clamp(3rem, 7vw, 6.5rem);
  line-height: 0.94;
  letter-spacing: 0;
}

.lead {
  max-width: 620px;
  margin: 24px 0 36px;
  color: #dce6ef;
  font-size: 1.08rem;
  line-height: 1.7;
}

.preview-board {
  max-width: 430px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(16px);
}

.preview-row,
.preview-grid {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.preview-meter {
  height: 10px;
  margin: 16px 0;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.2);
}

.preview-meter span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #12b886, #ffd166);
}

.preview-grid div {
  flex: 1;
  padding: 14px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
}

.feature-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}

.feature-strip span {
  padding: 7px 10px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 999px;
  color: #e7fff6;
  font-size: 0.78rem;
  font-weight: 800;
}

small,
.subtle {
  color: #6d7786;
}

.auth-card {
  align-self: center;
  margin: 32px 7vw 32px 0;
  padding: 28px;
  border-radius: 8px;
  background: #ffffff;
  color: #17202a;
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.26);
}

.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  padding: 6px;
  border-radius: 8px;
  background: #eef2f6;
}

.mode-switch button,
.primary-btn {
  border: 0;
  border-radius: 7px;
}

.mode-switch button {
  padding: 10px;
  background: transparent;
  color: #536071;
  font-weight: 800;
}

.mode-switch .active {
  background: #17202a;
  color: #ffffff;
}

h2 {
  margin: 26px 0 6px;
  font-size: 1.8rem;
  letter-spacing: 0;
}

form {
  display: grid;
  gap: 16px;
  margin-top: 22px;
}

label {
  display: grid;
  gap: 8px;
  color: #3a4656;
  font-size: 0.92rem;
  font-weight: 800;
}

input {
  width: 100%;
  min-height: 48px;
  border: 1px solid #d9e0e8;
  border-radius: 8px;
  padding: 0 14px;
  outline: none;
}

input:focus {
  border-color: #12b886;
  box-shadow: 0 0 0 4px rgba(18, 184, 134, 0.14);
}

.primary-btn {
  min-height: 50px;
  background: #12b886;
  color: #082018;
  font-weight: 900;
}

.primary-btn:disabled {
  opacity: 0.65;
}

.message {
  margin: 0;
  color: #c92a2a;
  font-weight: 700;
}

@media (max-width: 860px) {
  .auth-shell {
    grid-template-columns: 1fr;
  }

  .brand-panel {
    padding: 40px 22px 18px;
  }

  .auth-card {
    margin: 18px 22px 40px;
  }
}
</style>
