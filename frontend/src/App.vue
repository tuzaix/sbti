<template>
  <div class="app">
    <!-- 路由切换 -->
    <div v-if="currentRoute === 'admin'">
      <AdminDashboard @go-to-test="goToTest" />
    </div>
    
    <!-- 原测试界面 -->
    <div v-else>
      <!-- 首页 -->
      <div v-if="currentPage === 'home'" class="home-page">
        <div class="header">
          <h1 class="title">MBTI已经过时，SBTI来了</h1>
          <p class="subtitle">31道题，15个维度，27种人格</p>
          <button class="start-btn" @click="startTest">开始测试</button>
        </div>
        <div class="disclaimer">
          非专业心理测试，纯属娱乐，请勿当真
        </div>
      </div>

      <!-- 答题页 -->
      <div v-if="currentPage === 'quiz'" class="quiz-page">
        <div class="progress-bar">
          <div class="progress-fill" :style="{ width: progress + '%' }"></div>
        </div>
        <div class="progress-text">{{ currentQuestionIndex + 1 }}/{{ questions.length }}</div>
        
        <div class="question">{{ currentQuestion.title }}</div>
        
        <div class="options">
          <button 
            class="option-btn" 
            :class="{ selected: selectedAnswer === 'A' }"
            @click="selectAnswer('A')"
          >
            {{ currentQuestion.optionA }}
          </button>
          <button 
            class="option-btn" 
            :class="{ selected: selectedAnswer === 'B' }"
            @click="selectAnswer('B')"
          >
            {{ currentQuestion.optionB }}
          </button>
        </div>
      </div>

      <!-- 结果页 -->
      <div v-if="currentPage === 'result'" class="result-page">
        <div class="result">
          <h2 class="result-title">你的SBTI人格：{{ result.code }} {{ result.name }}</h2>
          <p class="result-match">匹配度：{{ result.match_percentage }}%</p>
          
          <div class="personality-image">
            <img :src="`/images/personalities/${result.code}.png`" :alt="result.name" @error="handleImageError">
          </div>
          
          <p class="result-description">{{ result.description }}</p>
          
          <div class="dimensions">
            <div v-for="(score, dimension) in result.dimensions" :key="dimension" class="dimension-item">
              <div class="dimension-name">{{ dimension }}</div>
              <div class="dimension-bar">
                <div class="dimension-fill" :style="{ width: score + '%' }"></div>
              </div>
              <div class="dimension-score">{{ score }}</div>
            </div>
          </div>
          
          <div class="action-buttons">
            <button class="share-btn" @click="shareResult" :disabled="isGeneratingImage">
              <span v-if="isGeneratingImage">生成中...</span>
              <span v-else>生成分享图片</span>
            </button>
            <button class="restart-btn" @click="restartTest">重新测试</button>
          </div>
        </div>
        <div class="disclaimer">
          非专业心理测试，纯属娱乐，请勿当真
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import AdminDashboard from './AdminDashboard.vue'

const API_BASE = 'http://localhost:8000'

export default {
  name: 'App',
  components: {
    AdminDashboard
  },
  data() {
    return {
      currentRoute: 'test', // 'test' 或 'admin'
      currentPage: 'home',
      questions: [],
      currentQuestionIndex: 0,
      answers: [],
      selectedAnswer: null,
      result: null,
      isGeneratingImage: false
    }
  },
  computed: {
    currentQuestion() {
      return this.questions[this.currentQuestionIndex] || {}
    },
    progress() {
      return ((this.currentQuestionIndex + 1) / this.questions.length) * 100
    }
  },
  async mounted() {
    // 检查URL路由
    this.checkUrlRoute()
    await this.loadQuestions()
  },
  methods: {
    async loadQuestions() {
      try {
        const response = await axios.get(`${API_BASE}/api/questions`)
        this.questions = response.data
      } catch (error) {
        console.error('加载题目失败:', error)
        alert('加载题目失败，请刷新页面重试')
      }
    },
    
    startTest() {
      this.currentPage = 'quiz'
      this.currentQuestionIndex = 0
      this.answers = []
      this.selectedAnswer = null
    },
    
    selectAnswer(choice) {
      this.selectedAnswer = choice
      
      // 保存答案
      this.answers.push({
        question_id: this.currentQuestion.id,
        choice: choice
      })
      
      // 延迟一下再进入下一题，让用户看到选择效果
      setTimeout(() => {
        if (this.currentQuestionIndex < this.questions.length - 1) {
          this.currentQuestionIndex++
          this.selectedAnswer = null
        } else {
          // 最后一题，提交答案
          this.submitAnswers()
        }
      }, 300)
    },
    
    async submitAnswers() {
      try {
        const response = await axios.post(`${API_BASE}/api/submit`, {
          answers: this.answers
        })
        
        this.result = response.data
        this.currentPage = 'result'
      } catch (error) {
        console.error('提交答案失败:', error)
        alert('提交答案失败，请重试')
      }
    },
    
    async shareResult() {
      try {
        // 显示加载状态
        this.isGeneratingImage = true
        
        // 调用后端生成分享图片
        const response = await axios.post(`${API_BASE}/api/generate-share-image`, {
          answers: this.answers
        })
        
        const { image, share_text: shareText } = response.data
        
        // 创建临时图片元素
        const img = new Image()
        img.src = image
        
        img.onload = async () => {
          // 尝试使用 Web Share API 分享图片
          if (navigator.share && navigator.canShare) {
            try {
              // 将base64转换为blob
              const response = await fetch(image)
              const blob = await response.blob()
              
              if (navigator.canShare({ files: [new File([blob], 'sbti-result.png', { type: 'image/png' })] })) {
                await navigator.share({
                  title: 'SBTI人格测试',
                  text: shareText,
                  files: [new File([blob], 'sbti-result.png', { type: 'image/png' })]
                })
                this.isGeneratingImage = false
                return
              }
            } catch (error) {
              console.log('Web Share API 失败，降级处理')
            }
          }
          
          // 降级方案：下载图片
          this.downloadImage(image, `sbti-${this.result.code}.png`)
          
          // 同时复制文字
          if (navigator.clipboard) {
            await navigator.clipboard.writeText(shareText)
            alert('图片已下载，结果文字已复制到剪贴板')
          } else {
            alert('图片已下载')
          }
          
          this.isGeneratingImage = false
        }
        
        img.onerror = () => {
          this.isGeneratingImage = false
          alert('图片生成失败，请重试')
        }
        
      } catch (error) {
        console.error('生成分享图片失败:', error)
        this.isGeneratingImage = false
        alert('生成分享图片失败，请重试')
      }
    },
    
    downloadImage(dataUrl, filename) {
      // 下载图片函数
      const link = document.createElement('a')
      link.href = dataUrl
      link.download = filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    },
    
    handleImageError(event) {
      // 图片加载失败时显示人格代码文字，使用矩形样式
      event.target.style.display = 'none'
      event.target.parentElement.innerHTML = `<div style="width: 100%; height: 200px; display: flex; align-items: center; justify-content: center; background-color: #f8f9fa; border-radius: 12px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);"><span style="font-size: 48px; font-weight: bold; color: #e74c3c;">${this.result.code}</span></div>`
    },
    
    restartTest() {
      this.currentPage = 'home'
      this.answers = []
      this.currentQuestionIndex = 0
      this.selectedAnswer = null
      this.result = null
    },
    
    goToAdmin() {
      this.currentRoute = 'admin'
    },
    
    goToTest() {
      this.currentRoute = 'test'
      this.currentPage = 'home'
    },
    
    checkUrlRoute() {
      // 获取当前URL路径
      const path = window.location.pathname
      
      // 检查是否是管理后台路径
      if (path === '/admin' || path.startsWith('/admin')) {
        this.currentRoute = 'admin'
      } else {
        this.currentRoute = 'test'
      }
    }
  }
}
</script>

<style scoped>
.app {
  max-width: 600px;
  margin: 0 auto;
  min-height: 100vh;
  background-color: white;
  position: relative;
}

.home-page, .quiz-page, .result-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.quiz-page {
  padding: 20px;
}

.result-page {
  padding: 20px;
}
</style>