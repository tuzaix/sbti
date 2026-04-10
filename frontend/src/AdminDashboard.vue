<template>
  <div class="admin-dashboard">
    <!-- 登录页面 -->
    <div v-if="!isLoggedIn" class="login-container">
      <div class="login-box">
        <h2>SBTI 管理后台</h2>
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label>用户名</label>
            <input 
              v-model="loginForm.username" 
              type="text" 
              placeholder="请输入用户名"
              required
            >
          </div>
          <div class="form-group">
            <label>密码</label>
            <input 
              v-model="loginForm.password" 
              type="password" 
              placeholder="请输入密码"
              required
            >
          </div>
          <button type="submit" class="login-btn" :disabled="isLoggingIn">
            <span v-if="isLoggingIn">登录中...</span>
            <span v-else>登录</span>
          </button>
        </form>
        <div v-if="loginError" class="error-message">{{ loginError }}</div>
      </div>
    </div>

    <!-- 管理后台主界面 -->
    <div v-else class="dashboard-container">
      <!-- 顶部导航 -->
      <div class="header">
        <h1>SBTI 管理后台</h1>
        <div class="user-info">
          <button @click="goToTest" class="back-btn">返回测试</button>
          <span>{{ adminInfo.username }}</span>
          <button @click="handleLogout" class="logout-btn">退出</button>
        </div>
      </div>

      <!-- 侧边栏 -->
      <div class="sidebar">
        <div class="menu-item" :class="{ active: activeTab === 'overview' }" @click="activeTab = 'overview'">
          📊 数据概览
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'tests' }" @click="activeTab = 'tests'">
          📝 测试记录
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'stats' }" @click="activeTab = 'stats'">
          📈 统计分析
        </div>
        <div class="menu-item" :class="{ active: activeTab === 'database' }" @click="activeTab = 'database'">
          💾 数据库
        </div>
      </div>

      <!-- 主内容区 -->
      <div class="main-content">
        <!-- 数据概览 -->
        <div v-if="activeTab === 'overview'" class="tab-content">
          <h2>数据概览</h2>
          <div class="stats-grid">
            <div class="stat-card">
              <div class="stat-number">{{ overviewStats.total_tests || 0 }}</div>
              <div class="stat-label">总测试次数</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ overviewStats.unique_users || 0 }}</div>
              <div class="stat-label">独立用户数</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ overviewStats.recent_tests || 0 }}</div>
              <div class="stat-label">近30天测试</div>
            </div>
            <div class="stat-card">
              <div class="stat-number">{{ overviewStats.recent_unique_users || 0 }}</div>
              <div class="stat-label">近30天用户数</div>
            </div>
          </div>

          <!-- 人格分布图 -->
          <div class="personality-chart">
            <h3>人格分布统计</h3>
            <div class="chart-container">
              <div v-for="item in personalityDistribution" :key="item.code" class="chart-bar">
                <div class="bar-label">{{ item.code }} {{ item.name }}</div>
                <div class="bar-wrapper">
                  <div class="bar-fill" :style="{ width: item.percentage + '%' }"></div>
                </div>
                <div class="bar-value">{{ item.count }} ({{ item.percentage }}%)</div>
              </div>
            </div>
          </div>

          <!-- 最近测试记录 -->
          <div class="recent-tests">
            <h3>最近测试记录</h3>
            <div class="test-list">
              <div v-for="test in recentTests" :key="test.session_id" class="test-item">
                <div class="test-info">
                  <span class="test-code">{{ test.personality_code }}</span>
                  <span class="test-name">{{ test.personality_name }}</span>
                  <span class="test-match">{{ test.match_percentage }}%</span>
                </div>
                <div class="test-time">{{ formatDate(test.created_at) }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 测试记录 -->
        <div v-if="activeTab === 'tests'" class="tab-content">
          <h2>测试记录</h2>
          <div class="table-container">
            <table class="data-table">
              <thead>
                <tr>
                  <th>会话ID</th>
                  <th>人格代码</th>
                  <th>人格名称</th>
                  <th>匹配度</th>
                  <th>测试时间</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="test in allTests" :key="test.session_id">
                  <td>{{ test.session_id.substring(0, 8) }}...</td>
                  <td><span class="personality-code">{{ test.personality_code }}</span></td>
                  <td>{{ test.personality_name }}</td>
                  <td><span class="match-percentage">{{ test.match_percentage }}%</span></td>
                  <td>{{ formatDate(test.created_at) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- 统计分析 -->
        <div v-if="activeTab === 'stats'" class="tab-content">
          <h2>统计分析</h2>
          <div class="daily-trend">
            <h3>每日测试趋势（最近30天）</h3>
            <div class="trend-chart">
              <div v-for="day in dailyTrend" :key="day.date" class="trend-day">
                <div class="trend-bar" :style="{ height: getTrendHeight(day.count) + 'px' }"></div>
                <div class="trend-label">{{ formatShortDate(day.date) }}</div>
                <div class="trend-value">{{ day.count }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 数据库管理 -->
        <div v-if="activeTab === 'database'" class="tab-content">
          <h2>数据库管理</h2>
          <div class="database-stats">
            <div class="db-info">
              <p><strong>数据库大小:</strong> {{ databaseStats.db_size_mb }} MB</p>
              <p><strong>数据库路径:</strong> {{ databaseStats.db_path }}</p>
              <p><strong>首条记录:</strong> {{ formatDate(databaseStats.first_record_date) }}</p>
            </div>
            <div class="table-stats">
              <h4>表统计</h4>
              <div v-for="(count, table) in databaseStats.table_stats" :key="table" class="table-stat">
                <span class="table-name">{{ table }}:</span>
                <span class="table-count">{{ count }} 条记录</span>
              </div>
            </div>
            <button @click="handleCleanup" class="cleanup-btn" :disabled="isCleaning">
              <span v-if="isCleaning">清理中...</span>
              <span v-else>清理90天前数据</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export default {
  name: 'AdminDashboard',
  data() {
    return {
      isLoggedIn: false,
      isLoggingIn: false,
      loginError: '',
      loginForm: {
        username: '',
        password: ''
      },
      adminInfo: {},
      accessToken: '',
      activeTab: 'overview',
      overviewStats: {},
      personalityDistribution: [],
      recentTests: [],
      allTests: [],
      dailyTrend: [],
      databaseStats: {},
      isCleaning: false
    }
  },
  async mounted() {
    // 检查是否已登录
    const savedToken = localStorage.getItem('admin_token')
    const savedInfo = localStorage.getItem('admin_info')
    
    if (savedToken && savedInfo) {
      this.accessToken = savedToken
      this.adminInfo = JSON.parse(savedInfo)
      this.isLoggedIn = true
      await this.loadDashboardData()
    }
  },
  methods: {
    async handleLogin() {
      if (!this.loginForm.username || !this.loginForm.password) {
        this.loginError = '请输入用户名和密码'
        return
      }

      this.isLoggingIn = true
      this.loginError = ''

      try {
        const response = await axios.post(`${API_BASE}/api/admin/login`, {
          username: this.loginForm.username,
          password: this.loginForm.password
        })

        const { access_token, admin_info } = response.data
        
        this.accessToken = access_token
        this.adminInfo = admin_info
        this.isLoggedIn = true
        
        // 保存到本地存储
        localStorage.setItem('admin_token', access_token)
        localStorage.setItem('admin_info', JSON.stringify(admin_info))
        
        await this.loadDashboardData()
        
      } catch (error) {
        this.loginError = error.response?.data?.detail || '登录失败'
      } finally {
        this.isLoggingIn = false
      }
    },

    handleLogout() {
      this.isLoggedIn = false
      this.accessToken = ''
      this.adminInfo = {}
      localStorage.removeItem('admin_token')
      localStorage.removeItem('admin_info')
    },
    
    goToTest() {
      this.$emit('go-to-test')
    },

    async loadDashboardData() {
      try {
        // 获取统计数据
        const statsResponse = await axios.get(`${API_BASE}/api/admin/stats`, {
          headers: { 'Authorization': `Bearer ${this.accessToken}` }
        })
        
        this.overviewStats = statsResponse.data
        this.personalityDistribution = statsResponse.data.personality_distribution
        this.dailyTrend = statsResponse.data.daily_trend

        // 获取最近测试记录
        const recentResponse = await axios.get(`${API_BASE}/api/admin/recent-tests`, {
          headers: { 'Authorization': `Bearer ${this.accessToken}` }
        })
        
        this.recentTests = recentResponse.data.tests

        // 获取所有测试记录（更多）
        const allResponse = await axios.get(`${API_BASE}/api/admin/recent-tests?limit=200`, {
          headers: { 'Authorization': `Bearer ${this.accessToken}` }
        })
        
        this.allTests = allResponse.data.tests

        // 获取数据库统计
        const dbResponse = await axios.get(`${API_BASE}/api/admin/database-stats`, {
          headers: { 'Authorization': `Bearer ${this.accessToken}` }
        })
        
        this.databaseStats = dbResponse.data

      } catch (error) {
        console.error('加载仪表板数据失败:', error)
        if (error.response?.status === 401) {
          this.handleLogout()
        }
      }
    },

    async handleCleanup() {
      if (!confirm('确定要清理90天前的数据吗？此操作不可恢复。')) {
        return
      }

      this.isCleaning = true
      
      try {
        const response = await axios.delete(`${API_BASE}/api/admin/cleanup-old-data`, {
          headers: { 'Authorization': `Bearer ${this.accessToken}` }
        })
        
        alert(response.data.message)
        await this.loadDashboardData()
        
      } catch (error) {
        alert('清理数据失败: ' + (error.response?.data?.detail || '未知错误'))
      } finally {
        this.isCleaning = false
      }
    },

    formatDate(dateString) {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    },

    formatShortDate(dateString) {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleDateString('zh-CN', {
        month: '2-digit',
        day: '2-digit'
      })
    },

    getTrendHeight(count) {
      const maxCount = Math.max(...this.dailyTrend.map(d => d.count))
      return maxCount > 0 ? (count / maxCount) * 100 : 0
    }
  }
}
</script>

<style scoped>
.admin-dashboard {
  min-height: 100vh;
  background-color: #f5f5f5;
}

/* 登录页面样式 */
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-box {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  width: 100%;
  max-width: 400px;
}

.login-box h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
  font-size: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #555;
  font-weight: 500;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 16px;
  transition: border-color 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #e74c3c;
}

.login-btn {
  width: 100%;
  padding: 12px;
  background-color: #e74c3c;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.3s;
}

.login-btn:hover:not(:disabled) {
  background-color: #c0392b;
}

.login-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.error-message {
  color: #e74c3c;
  text-align: center;
  margin-top: 15px;
  font-size: 14px;
}

/* 仪表板样式 */
.dashboard-container {
  display: flex;
  min-height: 100vh;
}

.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 70px;
  background: linear-gradient(135deg, #2c3e50, #34495e);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  z-index: 1000;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.logout-btn {
  background-color: #e74c3c;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.3s;
}

.logout-btn:hover {
  background-color: #c0392b;
}

.back-btn {
  background-color: #3498db;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.3s;
  margin-right: 15px;
}

.back-btn:hover {
  background-color: #2980b9;
}

.sidebar {
  position: fixed;
  left: 0;
  top: 70px;
  bottom: 0;
  width: 250px;
  background: linear-gradient(135deg, #34495e, #2c3e50);
  padding: 20px 0;
  overflow-y: auto;
  box-shadow: 4px 0 12px rgba(0, 0, 0, 0.1);
}

.menu-item {
  padding: 15px 20px;
  color: #ecf0f1;
  cursor: pointer;
  transition: all 0.3s;
  border-left: 3px solid transparent;
}

.menu-item:hover {
  background-color: #2c3e50;
  border-left-color: #e74c3c;
}

.menu-item.active {
  background-color: #2c3e50;
  border-left-color: #e74c3c;
  font-weight: 500;
}

.main-content {
  margin-left: 250px;
  margin-top: 70px;
  padding: 40px;
  min-height: calc(100vh - 70px);
  background: linear-gradient(135deg, #f8f9fa, #e9ecef);
}

.tab-content h2 {
  margin-bottom: 30px;
  color: #2c3e50;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: -0.5px;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  padding: 30px 20px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  text-align: center;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
  position: relative;
  overflow: hidden;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #e74c3c, #c0392b);
}

.stat-number {
  font-size: 36px;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 8px;
  font-family: 'Arial', sans-serif;
  line-height: 1;
}

.stat-label {
  color: #7f8c8d;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 500;
  margin-top: 5px;
}

/* 人格分布图表 */
.personality-chart {
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.personality-chart h3 {
  margin-bottom: 25px;
  color: #2c3e50;
  font-size: 20px;
  font-weight: 600;
}

.chart-container {
  max-height: 400px;
  overflow-y: auto;
  padding-right: 10px;
}

.chart-container::-webkit-scrollbar {
  width: 6px;
}

.chart-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.chart-container::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chart-container::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.chart-bar {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  padding: 8px 0;
  transition: all 0.3s ease;
}

.chart-bar:hover {
  background-color: #f8f9fa;
  border-radius: 6px;
  padding: 8px 12px;
  margin: 0 -12px 12px -12px;
}

.bar-label {
  width: 140px;
  font-size: 13px;
  color: #2c3e50;
  font-weight: 500;
  flex-shrink: 0;
}

.bar-wrapper {
  flex: 1;
  height: 8px;
  background-color: #e9ecef;
  border-radius: 4px;
  margin: 0 15px;
  overflow: hidden;
  box-shadow: inset 0 1px 2px rgba(0,0,0,0.1);
}

.bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #3498db, #2980b9);
  border-radius: 4px;
  transition: width 0.6s ease;
  position: relative;
}

.bar-fill::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.bar-value {
  width: 70px;
  text-align: right;
  font-size: 11px;
  color: #6c757d;
  font-weight: 500;
}

/* 最近测试记录 */
.recent-tests {
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.recent-tests h3 {
  margin-bottom: 25px;
  color: #2c3e50;
  font-size: 20px;
  font-weight: 600;
}

.test-list {
  max-height: 300px;
  overflow-y: auto;
  padding-right: 10px;
}

.test-list::-webkit-scrollbar {
  width: 6px;
}

.test-list::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.test-list::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.test-list::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.test-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.test-item:hover {
  background-color: #f8f9fa;
  margin: 0 -15px;
  padding: 15px 15px;
  border-radius: 6px;
}

.test-item:last-child {
  border-bottom: none;
}

.test-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.test-code {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  color: white;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  box-shadow: 0 2px 4px rgba(231, 76, 60, 0.3);
  flex-shrink: 0;
}

.test-name {
  color: #2c3e50;
  font-weight: 500;
  font-size: 14px;
}

.test-match {
  color: #27ae60;
  font-weight: 600;
  font-size: 13px;
  background: rgba(39, 174, 96, 0.1);
  padding: 2px 6px;
  border-radius: 4px;
}

.test-time {
  color: #6c757d;
  font-size: 11px;
  font-weight: 400;
}

/* 数据表格 */
.table-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  overflow-x: auto;
  margin-top: 20px;
}

.data-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  border: none;
}

.data-table th {
  background: linear-gradient(135deg, #34495e, #2c3e50);
  color: white;
  padding: 16px 20px;
  text-align: left;
  font-weight: 500;
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 2px solid #27ae60;
}

.data-table td {
  padding: 14px 20px;
  border-bottom: 1px solid #f0f0f0;
  transition: all 0.3s ease;
}

.data-table tr:hover {
  background-color: #f8f9fa;
  transform: scale(1.01);
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.data-table tr:first-child td {
  border-top: none;
}

.personality-code {
  background: linear-gradient(135deg, #e74c3c, #c0392b);
  color: white;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  box-shadow: 0 2px 4px rgba(231, 76, 60, 0.3);
  flex-shrink: 0;
}

.match-percentage {
  color: #27ae60;
  font-weight: 600;
  background: rgba(39, 174, 96, 0.1);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

/* 每日趋势图 */
.daily-trend {
  background: white;
  padding: 25px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.daily-trend h3 {
  margin-bottom: 20px;
  color: #2c3e50;
}

.trend-chart {
  display: flex;
  align-items: end;
  gap: 5px;
  height: 200px;
  padding: 20px 0;
  overflow-x: auto;
}

.trend-day {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 40px;
}

.trend-bar {
  width: 30px;
  background: linear-gradient(to top, #3498db, #2980b9);
  border-radius: 4px 4px 0 0;
  margin-bottom: 10px;
  transition: height 0.3s ease;
}

.trend-label {
  font-size: 10px;
  color: #7f8c8d;
  margin-bottom: 5px;
}

.trend-value {
  font-size: 12px;
  color: #2c3e50;
  font-weight: bold;
}

/* 数据库管理 */
.database-stats {
  background: white;
  padding: 25px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.db-info {
  margin-bottom: 20px;
}

.db-info p {
  margin: 10px 0;
  color: #2c3e50;
}

.table-stats {
  margin-bottom: 25px;
}

.table-stats h4 {
  margin-bottom: 15px;
  color: #2c3e50;
}

.table-stat {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #ecf0f1;
}

.table-stat:last-child {
  border-bottom: none;
}

.table-name {
  color: #2c3e50;
  font-weight: 500;
}

.table-count {
  color: #7f8c8d;
}

.cleanup-btn {
  background-color: #e74c3c;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background-color 0.3s;
}

.cleanup-btn:hover:not(:disabled) {
  background-color: #c0392b;
}

.cleanup-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

/* 响应式设计 */

/* 大屏幕 (1200px以上) - 4列布局 */
@media (min-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

/* 中等屏幕 (768px-1199px) - 2列布局 */
@media (min-width: 768px) and (max-width: 1199px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* 小屏幕 (768px以下) - 1列布局 */
@media (max-width: 767px) {
  .sidebar {
    position: fixed;
    left: -250px;
    transition: left 0.3s;
  }
  
  .main-content {
    margin-left: 0;
    padding: 20px 15px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .stat-card {
    padding: 25px 15px;
  }
  
  .stat-number {
    font-size: 28px;
  }
  
  .chart-bar {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .bar-label {
    width: auto;
    margin-bottom: 5px;
    font-size: 12px;
  }
  
  .bar-wrapper {
    width: 100%;
    margin: 5px 0;
  }
  
  .header {
    padding: 0 15px;
  }
  
  .header h1 {
    font-size: 18px;
  }
  
  .user-info {
    gap: 10px;
  }
  
  .back-btn, .logout-btn {
    padding: 6px 12px;
    font-size: 12px;
  }
}

/* 超小屏幕 (480px以下) */
@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  
  .stat-card {
    padding: 20px 10px;
    border-radius: 8px;
  }
  
  .stat-number {
    font-size: 24px;
  }
  
  .stat-label {
    font-size: 11px;
  }
  
  .main-content {
    padding: 15px 10px;
  }
  
  .personality-chart {
    padding: 20px 15px;
  }
  
  .recent-tests {
    padding: 20px 15px;
  }
}
</style>