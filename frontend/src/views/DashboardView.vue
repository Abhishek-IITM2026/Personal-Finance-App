<template>
  <main class="command-center">
    <aside class="sidebar">
      <div class="brand-block">
        <div class="logo">FT</div>
        <div>
          <strong>FinTrack AI</strong>
          <span>Money OS</span>
        </div>
      </div>

      <nav aria-label="Dashboard sections">
        <a href="#overview">Overview</a>
        <a href="#intelligence">Intelligence</a>
        <a href="#planner">Planner</a>
        <a href="#transactions">Transactions</a>
      </nav>

      <div class="sidebar-signal">
        <span>Health Score</span>
        <strong>{{ summary.health_score || 0 }}/100</strong>
        <div class="mini-meter"><span :style="{ width: `${summary.health_score || 0}%` }"></span></div>
      </div>

      <button class="ghost-btn" @click="logout">Logout</button>
    </aside>

    <section class="workspace">
      <header id="overview" class="hero-panel">
        <div class="hero-copy">
          <p class="eyebrow">Personal finance command center</p>
          <h1>{{ greeting }}, {{ firstName }}</h1>
          <p>
            Track every rupee, plan budgets, automate recurring money, simulate savings, and let AI-style insights point out what needs attention.
          </p>
          <div class="hero-actions">
            <button class="primary-btn" @click="seedDemoData" :disabled="loading">Load showcase data</button>
            <button class="secondary-btn" @click="exportTransactions" :disabled="!transactions.length">Export CSV</button>
          </div>
        </div>

        <div class="score-dial" :style="scoreStyle" aria-label="Finance health score">
          <div>
            <span>Finance score</span>
            <strong>{{ summary.health_score || 0 }}</strong>
            <small>{{ scoreLabel }}</small>
          </div>
        </div>

        <div class="hero-stats">
          <article>
            <span>Runway</span>
            <strong>{{ summary.runway_months || 0 }} mo</strong>
          </article>
          <article>
            <span>Projected close</span>
            <strong>{{ currency(summary.projected_month_end) }}</strong>
          </article>
          <article>
            <span>Recurring load</span>
            <strong>{{ currency(summary.recurring_expense) }}</strong>
          </article>
        </div>
      </header>

      <section class="metrics">
        <article v-for="metric in metrics" :key="metric.label" class="metric-card">
          <span>{{ metric.label }}</span>
          <strong>{{ metric.value }}</strong>
          <small>{{ metric.caption }}</small>
        </article>
      </section>

      <section id="intelligence" class="intelligence-grid">
        <article class="panel cashflow-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Live analytics</p>
              <h2>Cashflow skyline</h2>
            </div>
            <span>{{ summary.transaction_count }} entries</span>
          </div>
          <div class="bar-chart" aria-label="Monthly income and expense chart">
            <div v-for="item in trend" :key="item.month" class="bar-group">
              <div class="bars">
                <span class="income-bar" :style="{ height: barHeight(item.income) }"></span>
                <span class="expense-bar" :style="{ height: barHeight(item.expense) }"></span>
              </div>
              <small>{{ item.month.split(' ')[0] }}</small>
            </div>
          </div>
          <div class="legend">
            <span><i class="income-dot"></i> Income</span>
            <span><i class="expense-dot"></i> Expense</span>
          </div>
        </article>

        <article class="panel radar-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Control radar</p>
              <h2>Money pressure map</h2>
            </div>
          </div>
          <div class="radar-list">
            <div>
              <span>Budget pressure</span>
              <strong>{{ summary.average_budget_usage || 0 }}%</strong>
              <div class="line-meter"><span :style="{ width: pressureWidth(summary.average_budget_usage) }"></span></div>
            </div>
            <div>
              <span>Goal progress</span>
              <strong>{{ summary.goal_progress || 0 }}%</strong>
              <div class="line-meter green"><span :style="{ width: pressureWidth(summary.goal_progress) }"></span></div>
            </div>
            <div>
              <span>Savings rate</span>
              <strong>{{ summary.savings_rate || 0 }}%</strong>
              <div class="line-meter amber"><span :style="{ width: pressureWidth(summary.savings_rate) }"></span></div>
            </div>
          </div>
        </article>

        <article class="panel coach-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">AI-style coach</p>
              <h2>Next best moves</h2>
            </div>
          </div>
          <div class="coach-stack">
            <article v-for="tip in tips.slice(0, 4)" :key="tip">
              <span>Signal</span>
              <p>{{ tip }}</p>
            </article>
          </div>
        </article>
      </section>

      <section class="lab-grid">
        <article class="panel simulator-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Scenario studio</p>
              <h2>What-if simulator</h2>
            </div>
            <strong>{{ currency(scenarioResult) }}</strong>
          </div>
          <div class="slider-grid">
            <label>
              Monthly expense cut
              <input v-model.number="scenario.expenseCut" type="range" min="0" max="50000" step="1000" />
              <span>{{ currency(scenario.expenseCut) }}</span>
            </label>
            <label>
              Extra monthly income
              <input v-model.number="scenario.extraIncome" type="range" min="0" max="50000" step="1000" />
              <span>{{ currency(scenario.extraIncome) }}</span>
            </label>
            <label>
              Time horizon
              <input v-model.number="scenario.months" type="range" min="1" max="36" step="1" />
              <span>{{ scenario.months }} months</span>
            </label>
          </div>
        </article>

        <article class="panel category-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Spending gravity</p>
              <h2>Category focus</h2>
            </div>
          </div>
          <div class="category-list">
            <div v-for="category in topCategories" :key="category.category" class="category-row">
              <div>
                <strong>{{ category.category }}</strong>
                <span>{{ currency(category.amount) }}</span>
              </div>
              <div class="category-meter">
                <span :style="{ width: categoryWidth(category.amount) }"></span>
              </div>
            </div>
            <p v-if="!topCategories.length" class="empty">Add expenses to unlock category analytics.</p>
          </div>
        </article>
      </section>

      <section id="planner" class="planner-grid">
        <article class="panel budget-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Budget studio</p>
              <h2>Guardrails by category</h2>
            </div>
          </div>
          <form class="compact-form" @submit.prevent="saveBudget">
            <input v-model.trim="budgetForm.category" placeholder="Category" required />
            <input v-model.number="budgetForm.limit_amount" min="1" type="number" placeholder="Monthly limit" required />
            <input v-model="budgetForm.color" type="color" aria-label="Budget color" />
            <button class="primary-btn" type="submit">Add</button>
          </form>
          <div class="stack-list">
            <article v-for="budget in budgets" :key="budget.id" class="budget-item">
              <div>
                <strong>{{ budget.category }}</strong>
                <span>{{ currency(budget.spent) }} of {{ currency(budget.limit_amount) }}</span>
              </div>
              <div class="category-meter">
                <span :style="{ width: pressureWidth(budget.usage), background: budget.color }"></span>
              </div>
              <button class="text-btn" @click="deleteBudget(budget.id)">Remove</button>
            </article>
            <p v-if="!budgets.length" class="empty">Create budgets to see pressure alerts.</p>
          </div>
        </article>

        <article class="panel goal-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Goal vault</p>
              <h2>Savings missions</h2>
            </div>
          </div>
          <form class="goal-form" @submit.prevent="saveGoal">
            <input v-model.trim="goalForm.name" placeholder="Goal name" required />
            <input v-model.number="goalForm.target_amount" min="1" type="number" placeholder="Target" required />
            <input v-model.number="goalForm.current_amount" min="0" type="number" placeholder="Saved" />
            <input v-model="goalForm.target_date" type="date" required />
            <select v-model="goalForm.priority">
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
            <button class="primary-btn" type="submit">Create</button>
          </form>
          <div class="stack-list">
            <article v-for="goal in goals" :key="goal.id" class="goal-item">
              <div>
                <strong>{{ goal.name }}</strong>
                <span>{{ currency(goal.current_amount) }} / {{ currency(goal.target_amount) }} by {{ formatDate(goal.target_date) }}</span>
              </div>
              <div class="category-meter">
                <span :style="{ width: pressureWidth(goal.progress) }"></span>
              </div>
              <div class="inline-actions">
                <button class="text-btn" @click="boostGoal(goal)">Add 5%</button>
                <button class="text-btn danger" @click="deleteGoal(goal.id)">Remove</button>
              </div>
            </article>
            <p v-if="!goals.length" class="empty">Create a goal to track progress.</p>
          </div>
        </article>

        <article class="panel recurring-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Automation bay</p>
              <h2>Recurring money</h2>
            </div>
          </div>
          <form class="recurring-form" @submit.prevent="saveRecurring">
            <input v-model.trim="recurringForm.title" placeholder="Rent, SIP, salary" required />
            <input v-model.number="recurringForm.amount" min="1" type="number" placeholder="Amount" required />
            <input v-model.trim="recurringForm.category" placeholder="Category" required />
            <select v-model="recurringForm.type">
              <option value="income">Income</option>
              <option value="expense">Expense</option>
            </select>
            <select v-model="recurringForm.frequency">
              <option value="weekly">Weekly</option>
              <option value="monthly">Monthly</option>
              <option value="quarterly">Quarterly</option>
              <option value="yearly">Yearly</option>
            </select>
            <input v-model="recurringForm.next_date" type="date" required />
            <button class="primary-btn" type="submit">Schedule</button>
          </form>
          <div class="stack-list">
            <article v-for="item in recurring" :key="item.id" class="recurring-item">
              <div>
                <strong>{{ item.title }}</strong>
                <span>{{ currency(item.amount) }} {{ item.frequency }} from {{ formatDate(item.next_date) }}</span>
              </div>
              <div class="inline-actions">
                <button class="text-btn" @click="applyRecurring(item.id)">Post now</button>
                <button class="text-btn danger" @click="deleteRecurring(item.id)">Remove</button>
              </div>
            </article>
            <p v-if="!recurring.length" class="empty">Schedule predictable money flows.</p>
          </div>
        </article>
      </section>

      <section id="transactions" class="transaction-grid">
        <article class="panel form-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Ledger control</p>
              <h2>{{ editingId ? 'Update transaction' : 'New transaction' }}</h2>
            </div>
            <button v-if="editingId" class="text-btn" @click="resetForm">Cancel</button>
          </div>
          <form class="transaction-form" @submit.prevent="saveTransaction">
            <input v-model.trim="form.title" placeholder="Title" required />
            <input v-model.number="form.amount" min="1" step="0.01" type="number" placeholder="Amount" required />
            <select v-model="form.type">
              <option value="income">Income</option>
              <option value="expense">Expense</option>
            </select>
            <input v-model.trim="form.category" placeholder="Category" required />
            <input v-model="form.transaction_date" type="date" required />
            <textarea v-model.trim="form.note" rows="3" placeholder="Note"></textarea>
            <p v-if="message" class="message">{{ message }}</p>
            <button class="primary-btn" type="submit" :disabled="loading">
              {{ editingId ? 'Save changes' : 'Add transaction' }}
            </button>
          </form>
        </article>

        <article class="panel table-panel">
          <div class="panel-heading">
            <div>
              <p class="eyebrow">Activity stream</p>
              <h2>Recent transactions</h2>
            </div>
            <span>{{ transactions.length }} total</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Transaction</th>
                  <th>Category</th>
                  <th>Date</th>
                  <th>Amount</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="transaction in transactions" :key="transaction.id">
                  <td>
                    <strong>{{ transaction.title }}</strong>
                    <small>{{ transaction.note || transaction.type }}</small>
                  </td>
                  <td>{{ transaction.category }}</td>
                  <td>{{ formatDate(transaction.transaction_date) }}</td>
                  <td :class="transaction.type">{{ transaction.type === 'income' ? '+' : '-' }}{{ currency(transaction.amount) }}</td>
                  <td class="actions">
                    <button @click="editTransaction(transaction)">Edit</button>
                    <button @click="deleteTransaction(transaction.id)">Delete</button>
                  </td>
                </tr>
              </tbody>
            </table>
            <p v-if="!transactions.length" class="empty">Start by adding your first transaction.</p>
          </div>
        </article>
      </section>
    </section>
  </main>
</template>

<script>
import api from '../services/api'

const today = () => new Date().toISOString().slice(0, 10)

const blankForm = () => ({
  title: '',
  amount: 0,
  category: '',
  type: 'expense',
  note: '',
  transaction_date: today()
})

const blankBudget = () => ({
  category: '',
  limit_amount: '',
  color: '#12b886',
  period: 'monthly'
})

const blankGoal = () => ({
  name: '',
  target_amount: '',
  current_amount: 0,
  target_date: today(),
  priority: 'medium'
})

const blankRecurring = () => ({
  title: '',
  amount: '',
  category: '',
  type: 'expense',
  frequency: 'monthly',
  next_date: today(),
  is_active: true
})

export default {
  data() {
    return {
      user: JSON.parse(localStorage.getItem('user') || 'null'),
      loading: false,
      message: '',
      editingId: null,
      form: blankForm(),
      budgetForm: blankBudget(),
      goalForm: blankGoal(),
      recurringForm: blankRecurring(),
      transactions: [],
      budgets: [],
      goals: [],
      recurring: [],
      summary: {
        income: 0,
        expenses: 0,
        savings: 0,
        savings_rate: 0,
        health_score: 0,
        transaction_count: 0,
        top_categories: [],
        monthly_trend: [],
        projected_month_end: 0,
        recurring_expense: 0,
        recurring_income: 0,
        runway_months: 0,
        average_budget_usage: 0,
        goal_progress: 0
      },
      tips: [],
      scenario: {
        expenseCut: 5000,
        extraIncome: 0,
        months: 12
      }
    }
  },
  computed: {
    firstName() {
      return this.user?.name?.split(' ')[0] || 'Investor'
    },
    greeting() {
      const hour = new Date().getHours()
      if (hour < 12) return 'Good morning'
      if (hour < 18) return 'Good afternoon'
      return 'Good evening'
    },
    scoreStyle() {
      const score = Math.min(100, Math.max(0, this.summary.health_score || 0))
      return {
        background: `conic-gradient(#12b886 0 ${score}%, #edf2f7 ${score}% 100%)`
      }
    },
    scoreLabel() {
      const score = this.summary.health_score || 0
      if (score >= 80) return 'Excellent'
      if (score >= 60) return 'Stable'
      if (score >= 40) return 'Needs focus'
      return 'Build data'
    },
    metrics() {
      return [
        { label: 'Income', value: this.currency(this.summary.income), caption: 'Total money in' },
        { label: 'Expenses', value: this.currency(this.summary.expenses), caption: 'Total money out' },
        { label: 'Savings', value: this.currency(this.summary.savings), caption: `${this.summary.savings_rate || 0}% savings rate` },
        { label: 'Budgets overrun', value: this.summary.over_budget_count || 0, caption: 'Categories needing control' },
        { label: 'Goal progress', value: `${this.summary.goal_progress || 0}%`, caption: 'Across all missions' }
      ]
    },
    trend() {
      return this.summary.monthly_trend.length
        ? this.summary.monthly_trend
        : [{ month: 'This month', income: 0, expense: 0 }]
    },
    topCategories() {
      return this.summary.top_categories.slice(0, 6)
    },
    maxTrendValue() {
      return Math.max(1, ...this.trend.flatMap((item) => [item.income, item.expense]))
    },
    maxCategoryValue() {
      return Math.max(1, ...this.topCategories.map((item) => item.amount))
    },
    scenarioResult() {
      const monthlyLift = (this.summary.savings || 0) + this.scenario.expenseCut + this.scenario.extraIncome
      return monthlyLift * this.scenario.months
    }
  },
  async mounted() {
    await this.loadDashboard()
  },
  methods: {
    async loadDashboard() {
      this.loading = true
      this.message = ''

      try {
        const [transactionsRes, summaryRes, insightsRes, budgetsRes, goalsRes, recurringRes] = await Promise.all([
          api.get('/transactions'),
          api.get('/summary'),
          api.get('/ai-insights'),
          api.get('/budgets'),
          api.get('/goals'),
          api.get('/recurring')
        ])

        this.transactions = transactionsRes.data
        this.summary = summaryRes.data
        this.tips = insightsRes.data.tips
        this.budgets = budgetsRes.data
        this.goals = goalsRes.data
        this.recurring = recurringRes.data
      } catch (error) {
        this.message = error.response?.data?.message || 'Could not load dashboard data.'
      } finally {
        this.loading = false
      }
    },
    async saveTransaction() {
      this.loading = true
      this.message = ''

      try {
        if (this.editingId) {
          await api.put(`/transactions/${this.editingId}`, this.form)
        } else {
          await api.post('/transactions', this.form)
        }

        this.resetForm()
        await this.loadDashboard()
      } catch (error) {
        this.message = error.response?.data?.message || 'Transaction could not be saved.'
      } finally {
        this.loading = false
      }
    },
    editTransaction(transaction) {
      this.editingId = transaction.id
      this.form = { ...transaction }
      document.querySelector('#transactions')?.scrollIntoView({ behavior: 'smooth' })
    },
    async deleteTransaction(id) {
      await api.delete(`/transactions/${id}`)
      await this.loadDashboard()
    },
    resetForm() {
      this.editingId = null
      this.form = blankForm()
    },
    async saveBudget() {
      await api.post('/budgets', this.budgetForm)
      this.budgetForm = blankBudget()
      await this.loadDashboard()
    },
    async deleteBudget(id) {
      await api.delete(`/budgets/${id}`)
      await this.loadDashboard()
    },
    async saveGoal() {
      await api.post('/goals', this.goalForm)
      this.goalForm = blankGoal()
      await this.loadDashboard()
    },
    async boostGoal(goal) {
      const bump = Math.max(goal.target_amount * 0.05, 500)
      const current_amount = Math.min(goal.target_amount, goal.current_amount + bump)
      await api.put(`/goals/${goal.id}`, { current_amount })
      await this.loadDashboard()
    },
    async deleteGoal(id) {
      await api.delete(`/goals/${id}`)
      await this.loadDashboard()
    },
    async saveRecurring() {
      await api.post('/recurring', this.recurringForm)
      this.recurringForm = blankRecurring()
      await this.loadDashboard()
    },
    async applyRecurring(id) {
      await api.post(`/recurring/${id}/apply`)
      await this.loadDashboard()
    },
    async deleteRecurring(id) {
      await api.delete(`/recurring/${id}`)
      await this.loadDashboard()
    },
    async seedDemoData() {
      const demoDate = today()
      const transactions = [
        { title: 'Monthly Salary', amount: 95000, category: 'Salary', type: 'income', transaction_date: demoDate },
        { title: 'Freelance Sprint', amount: 22000, category: 'Side Income', type: 'income', transaction_date: demoDate },
        { title: 'Rent', amount: 28000, category: 'Housing', type: 'expense', transaction_date: demoDate },
        { title: 'Groceries', amount: 9200, category: 'Food', type: 'expense', transaction_date: demoDate },
        { title: 'Metro and fuel', amount: 4800, category: 'Transport', type: 'expense', transaction_date: demoDate },
        { title: 'Mutual Fund SIP', amount: 15000, category: 'Investments', type: 'expense', transaction_date: demoDate },
        { title: 'Weekend dinner', amount: 3600, category: 'Lifestyle', type: 'expense', transaction_date: demoDate }
      ]
      const budgets = [
        { category: 'Food', limit_amount: 12000, color: '#3b82f6' },
        { category: 'Lifestyle', limit_amount: 7000, color: '#f97316' },
        { category: 'Transport', limit_amount: 6500, color: '#14b8a6' }
      ]
      const goals = [
        { name: 'Emergency Fund', target_amount: 300000, current_amount: 95000, target_date: '2026-12-31', priority: 'high' },
        { name: 'Goa Workation', target_amount: 65000, current_amount: 21000, target_date: '2026-09-15', priority: 'medium' }
      ]
      const recurring = [
        { title: 'Rent', amount: 28000, category: 'Housing', type: 'expense', frequency: 'monthly', next_date: demoDate },
        { title: 'SIP', amount: 15000, category: 'Investments', type: 'expense', frequency: 'monthly', next_date: demoDate },
        { title: 'Salary', amount: 95000, category: 'Salary', type: 'income', frequency: 'monthly', next_date: demoDate }
      ]

      this.loading = true
      await Promise.all([
        ...transactions.map((item) => api.post('/transactions', item)),
        ...budgets.map((item) => api.post('/budgets', item)),
        ...goals.map((item) => api.post('/goals', item)),
        ...recurring.map((item) => api.post('/recurring', item))
      ])
      await this.loadDashboard()
      this.loading = false
    },
    exportTransactions() {
      const header = ['Title', 'Amount', 'Category', 'Type', 'Date', 'Note']
      const rows = this.transactions.map((item) => [
        item.title,
        item.amount,
        item.category,
        item.type,
        item.transaction_date,
        item.note || ''
      ])
      const csv = [header, ...rows]
        .map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(','))
        .join('\n')
      const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'fintrack-transactions.csv'
      link.click()
      URL.revokeObjectURL(url)
    },
    logout() {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      this.$router.push('/')
    },
    currency(value) {
      return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
      }).format(value || 0)
    },
    formatDate(value) {
      return new Intl.DateTimeFormat('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }).format(new Date(value))
    },
    barHeight(value) {
      return `${Math.max(8, (value / this.maxTrendValue) * 178)}px`
    },
    categoryWidth(value) {
      return this.pressureWidth((value / this.maxCategoryValue) * 100)
    },
    pressureWidth(value) {
      return `${Math.min(100, Math.max(4, value || 0))}%`
    }
  }
}
</script>

<style scoped>
.command-center {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  background: linear-gradient(135deg, #f7fbff 0%, #f3f6ea 45%, #fff7ed 100%);
  color: #16202a;
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  gap: 26px;
  padding: 24px;
  background: #101820;
  color: #ffffff;
}

.brand-block {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-block strong,
.brand-block span {
  display: block;
}

.brand-block span,
.sidebar-signal span,
.panel-heading span,
small,
.empty,
.metric-card span,
.metric-card small {
  color: #6c7786;
}

.brand-block span,
.sidebar-signal span {
  color: #9fb0c3;
}

.logo {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #12b886;
  color: #082018;
  font-weight: 900;
}

nav {
  display: grid;
  gap: 10px;
}

nav a,
.ghost-btn {
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.07);
  color: #e7edf3;
  text-align: left;
  text-decoration: none;
}

.sidebar-signal {
  display: grid;
  gap: 8px;
  padding: 14px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.06);
}

.sidebar-signal strong {
  font-size: 1.45rem;
}

.ghost-btn {
  margin-top: auto;
}

.workspace {
  padding: 28px;
}

.hero-panel,
.metrics,
.intelligence-grid,
.lab-grid,
.planner-grid,
.transaction-grid,
.panel-heading,
.hero-stats,
.slider-grid,
.compact-form,
.goal-form,
.recurring-form,
.transaction-form {
  display: grid;
  gap: 18px;
}

.hero-panel {
  grid-template-columns: minmax(0, 1.25fr) 260px minmax(220px, 0.6fr);
  align-items: center;
  min-height: 330px;
  padding: 28px;
  border-radius: 8px;
  background:
    linear-gradient(135deg, rgba(16, 24, 32, 0.92), rgba(22, 32, 42, 0.78)),
    url("https://images.unsplash.com/photo-1554224154-26032fced8bd?auto=format&fit=crop&w=1800&q=80");
  background-size: cover;
  background-position: center;
  color: #ffffff;
  box-shadow: 0 24px 70px rgba(16, 24, 32, 0.18);
}

.hero-copy {
  max-width: 760px;
}

.eyebrow {
  margin: 0 0 8px;
  color: #0f8f6c;
  font-size: 0.76rem;
  font-weight: 900;
  text-transform: uppercase;
}

.hero-panel .eyebrow {
  color: #8ee6c3;
}

h1,
h2,
p {
  margin: 0;
}

h1 {
  font-size: clamp(2.6rem, 5vw, 5.5rem);
  line-height: 0.95;
  letter-spacing: 0;
}

h2 {
  font-size: 1.16rem;
  letter-spacing: 0;
}

.hero-copy p:not(.eyebrow) {
  max-width: 680px;
  margin-top: 18px;
  color: #e5edf4;
  line-height: 1.7;
}

.hero-actions,
.inline-actions,
.actions,
.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hero-actions {
  margin-top: 24px;
}

.primary-btn,
.secondary-btn,
.text-btn {
  min-height: 42px;
  border: 0;
  border-radius: 8px;
  padding: 0 16px;
  font-weight: 900;
}

.primary-btn {
  background: #12b886;
  color: #082018;
}

.secondary-btn {
  background: #ffffff;
  color: #17202a;
}

.text-btn {
  min-height: 34px;
  border: 1px solid #dbe3eb;
  background: #ffffff;
  color: #0f8f6c;
}

.danger {
  color: #c2410c;
}

.score-dial {
  width: 224px;
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  border-radius: 50%;
  box-shadow: inset 0 0 0 16px rgba(255, 255, 255, 0.12);
}

.score-dial > div {
  width: 152px;
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 3px;
  border-radius: 50%;
  background: #ffffff;
  color: #17202a;
  text-align: center;
}

.score-dial span,
.score-dial small {
  color: #5c6675;
  font-size: 0.78rem;
  font-weight: 800;
}

.score-dial strong {
  font-size: 3rem;
  line-height: 1;
}

.hero-stats {
  grid-template-columns: 1fr;
}

.hero-stats article {
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(12px);
}

.hero-stats span {
  display: block;
  color: #cdd8e5;
  font-size: 0.82rem;
}

.hero-stats strong {
  display: block;
  margin-top: 6px;
  font-size: 1.2rem;
}

.metrics {
  grid-template-columns: repeat(5, minmax(0, 1fr));
  margin: 20px 0;
}

.metric-card,
.panel {
  border: 1px solid rgba(199, 210, 221, 0.84);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 18px 50px rgba(25, 37, 50, 0.08);
}

.metric-card {
  display: grid;
  gap: 8px;
  min-height: 126px;
  padding: 18px;
}

.metric-card strong {
  font-size: 1.45rem;
}

.intelligence-grid {
  grid-template-columns: minmax(0, 1.2fr) minmax(290px, 0.55fr) minmax(300px, 0.75fr);
}

.lab-grid {
  grid-template-columns: minmax(360px, 0.7fr) minmax(0, 0.5fr);
  margin-top: 20px;
}

.planner-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-top: 20px;
}

.transaction-grid {
  grid-template-columns: minmax(320px, 0.45fr) minmax(0, 1fr);
  align-items: start;
  margin-top: 20px;
}

.panel {
  padding: 20px;
}

.panel-heading {
  grid-template-columns: 1fr auto;
  align-items: start;
  margin-bottom: 18px;
}

.bar-chart {
  height: 238px;
  display: grid;
  grid-template-columns: repeat(6, minmax(44px, 1fr));
  align-items: end;
  gap: 12px;
  padding: 12px 0;
}

.bar-group {
  display: grid;
  gap: 8px;
  justify-items: center;
}

.bars {
  height: 188px;
  display: flex;
  align-items: end;
  gap: 8px;
}

.bars span {
  width: 16px;
  min-height: 8px;
  border-radius: 7px 7px 0 0;
}

.income {
  color: #0f8f6c;
}

.expense {
  color: #c2410c;
}

.income-bar,
.income-dot {
  background: #12b886;
}

.expense-bar,
.expense-dot {
  background: #ff8a5b;
}

.legend {
  color: #526070;
}

.legend i {
  width: 10px;
  height: 10px;
  display: inline-block;
  margin-right: 6px;
  border-radius: 50%;
}

.radar-list,
.coach-stack,
.stack-list,
.category-list,
.slider-grid {
  display: grid;
  gap: 14px;
}

.radar-list > div,
.coach-stack article,
.budget-item,
.goal-item,
.recurring-item {
  display: grid;
  gap: 9px;
  padding: 14px;
  border: 1px solid #e5ebf1;
  border-radius: 8px;
  background: #f8fbfd;
}

.radar-list > div {
  grid-template-columns: 1fr auto;
}

.radar-list .line-meter {
  grid-column: 1 / -1;
}

.line-meter,
.mini-meter,
.category-meter {
  height: 10px;
  border-radius: 999px;
  background: #e8edf3;
  overflow: hidden;
}

.mini-meter {
  height: 8px;
}

.line-meter span,
.mini-meter span,
.category-meter span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #f97316;
}

.line-meter.green span,
.mini-meter span {
  background: #12b886;
}

.line-meter.amber span {
  background: #f59f00;
}

.coach-stack article span {
  color: #0f8f6c;
  font-size: 0.76rem;
  font-weight: 900;
  text-transform: uppercase;
}

.coach-stack p {
  color: #3c4858;
  line-height: 1.55;
}

.slider-grid label {
  display: grid;
  gap: 8px;
  color: #3b4654;
  font-weight: 800;
}

input[type="range"] {
  accent-color: #12b886;
}

.category-row {
  display: grid;
  gap: 8px;
}

.category-row div:first-child,
.budget-item > div:first-child,
.goal-item > div:first-child,
.recurring-item > div:first-child {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.category-row span,
.budget-item span,
.goal-item span,
.recurring-item span {
  color: #667386;
  font-size: 0.88rem;
}

.category-meter span {
  background: linear-gradient(90deg, #3b82f6, #12b886);
}

.compact-form {
  grid-template-columns: minmax(0, 1fr) 132px 48px 64px;
}

.goal-form {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.goal-form button {
  grid-column: 1 / -1;
}

.recurring-form {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.recurring-form button {
  grid-column: 1 / -1;
}

.transaction-form {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.transaction-form textarea,
.transaction-form .message,
.transaction-form button {
  grid-column: 1 / -1;
}

input,
select,
textarea {
  width: 100%;
  min-height: 42px;
  border: 1px solid #d7dfe8;
  border-radius: 8px;
  padding: 10px 12px;
  background: #ffffff;
  outline: none;
}

input[type="color"] {
  padding: 4px;
}

textarea {
  resize: vertical;
}

input:focus,
select:focus,
textarea:focus {
  border-color: #12b886;
  box-shadow: 0 0 0 4px rgba(18, 184, 134, 0.12);
}

.message {
  color: #c92a2a;
  font-weight: 800;
}

.table-wrap {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  padding: 14px 10px;
  border-bottom: 1px solid #eef2f6;
  text-align: left;
  white-space: nowrap;
}

th {
  color: #697586;
  font-size: 0.78rem;
  text-transform: uppercase;
}

td strong,
td small {
  display: block;
}

.actions {
  justify-content: flex-end;
}

.actions button {
  border: 1px solid #d7dfe8;
  border-radius: 7px;
  padding: 8px 10px;
  background: #ffffff;
}

@media (max-width: 1320px) {
  .hero-panel,
  .intelligence-grid,
  .planner-grid {
    grid-template-columns: 1fr 1fr;
  }

  .hero-copy,
  .cashflow-panel,
  .recurring-panel {
    grid-column: 1 / -1;
  }

  .metrics {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 980px) {
  .command-center {
    grid-template-columns: 1fr;
  }

  .sidebar {
    position: static;
    height: auto;
    flex-direction: row;
    align-items: center;
    overflow-x: auto;
  }

  nav {
    grid-auto-flow: column;
    grid-auto-columns: max-content;
  }

  .sidebar-signal {
    min-width: 180px;
  }

  .ghost-btn {
    margin-top: 0;
  }

  .hero-panel,
  .lab-grid,
  .transaction-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .workspace {
    padding: 18px;
  }

  .hero-panel,
  .metrics,
  .intelligence-grid,
  .planner-grid,
  .goal-form,
  .recurring-form,
  .transaction-form,
  .compact-form {
    grid-template-columns: 1fr;
  }

  .score-dial {
    width: 190px;
  }

  .bar-chart {
    grid-template-columns: repeat(3, minmax(56px, 1fr));
  }
}
</style>
