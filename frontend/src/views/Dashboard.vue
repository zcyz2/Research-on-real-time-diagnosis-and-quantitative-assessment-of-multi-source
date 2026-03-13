<template>
  <div class="dashboard">
    <div class="header">
      <h1>🌱 植物健康诊断系统</h1>
      <p class="subtitle">Plant Health Diagnosis System</p>
    </div>

    <div class="main-card">
      <!-- 图像上传区域 -->
      <div class="upload-section">
        <h3>📸 上传或拍摄植物图片</h3>
        <div class="upload-buttons">
          <label class="upload-btn file-btn">
            <input type="file" @change="handleImageUpload" accept="image/*" hidden>
            <span>📁 选择图片</span>
          </label>
          <label class="upload-btn camera-btn">
            <input type="file" @change="handleImageUpload" accept="image/*" capture="environment" hidden>
            <span>📷 拍照</span>
          </label>
        </div>

        <div v-if="previewImage" class="preview-container">
          <img :src="previewImage" alt="预览图片">
        </div>
      </div>

      <!-- 环境数据输入 -->
      <div class="env-section">
        <h3>🌤️ 环境数据</h3>
        <div class="env-form">
          <div class="form-item">
            <label>温度 (°C)</label>
            <input v-model.number="envData.temperature" type="number" placeholder="25">
          </div>
          <div class="form-item">
            <label>湿度 (%)</label>
            <input v-model.number="envData.humidity" type="number" placeholder="60">
          </div>
          <div class="form-item">
            <label>天气状况</label>
            <select v-model="envData.condition">
              <option value="sunny">☀️ 晴天 (Sunny)</option>
              <option value="cloudy">☁️ 多云 (Cloudy)</option>
              <option value="rainy">🌧️ 雨天 (Rainy)</option>
              <option value="overcast">🌥️ 阴天 (Overcast)</option>
            </select>
          </div>
          <button class="weather-api-btn" @click="fetchWeather">
            🌍 自动获取天气
          </button>
        </div>
      </div>

      <!-- 诊断按钮 -->
      <button class="diagnose-btn" @click="diagnose" :disabled="!imageBase64">
        🔍 开始诊断
      </button>

      <!-- 诊断结果 -->
      <div v-if="result" class="result-section">
        <h3>📊 诊断结果</h3>
        <div class="result-card">
          <div class="result-item">
            <label>胁迫类型 (Stress Type)</label>
            <div class="stress-type">{{ getStressTypeLabel(result.stress_type) }}</div>
          </div>
          <div class="result-item">
            <label>严重程度 (Severity)</label>
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: result.severity_percentage + '%' }"></div>
            </div>
            <span class="percentage">{{ result.severity_percentage }}%</span>
          </div>
          <div class="result-item">
            <label>置信度 (Confidence)</label>
            <span class="confidence">{{ (result.confidence * 100).toFixed(1) }}%</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { diagnoseImage } from '../api/diagnosis'

const envData = ref({ temperature: 25, humidity: 60, condition: 'sunny' })
const result = ref(null)
const imageBase64 = ref('')
const previewImage = ref('')

// 胁迫类型双语映射
const stressTypeMap = {
  'drought': '干旱胁迫 (Drought Stress)',
  'nutrient': '营养缺乏 (Nutrient Deficiency)',
  'disease': '病害 (Disease)',
  'pest': '虫害 (Pest)',
  'heat': '高温胁迫 (Heat Stress)',
  'cold': '低温胁迫 (Cold Stress)',
  'healthy': '健康 (Healthy)'
}

const getStressTypeLabel = (type) => {
  return stressTypeMap[type] || type
}

const handleImageUpload = (e) => {
  const file = e.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    imageBase64.value = reader.result
    previewImage.value = reader.result
  }
  reader.readAsDataURL(file)
}

const fetchWeather = async () => {
  try {
    // 尝试使用 IP 定位获取天气
    const ipResponse = await fetch('https://ipapi.co/json/')
    const ipData = await ipResponse.json()
    const { latitude, longitude } = ipData

    const weatherResponse = await fetch(
      `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current_weather=true`
    )
    const weatherData = await weatherResponse.json()
    envData.value.temperature = Math.round(weatherData.current_weather.temperature)

    const weatherCode = weatherData.current_weather.weathercode
    if (weatherCode === 0) envData.value.condition = 'sunny'
    else if (weatherCode <= 3) envData.value.condition = 'cloudy'
    else if (weatherCode <= 67) envData.value.condition = 'rainy'
    else envData.value.condition = 'overcast'

    alert('天气数据已自动填入')
  } catch (err) {
    alert('获取天气失败，请手动输入。错误: ' + err.message)
  }
}

const diagnose = async () => {
  if (!imageBase64.value) {
    alert('请先上传或拍摄图片')
    return
  }
  try {
    result.value = await diagnoseImage(imageBase64.value, envData.value)
  } catch (err) {
    alert('诊断失败: ' + err.message)
    console.error('诊断错误:', err)
  }
}
</script>

<style scoped>
* {
  box-sizing: border-box;
}

.dashboard {
  min-height: 100vh;
  background: linear-gradient(135deg, #a8e063 0%, #56ab2f 100%);
  padding: 20px;
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2rem;
  margin: 0;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
}

.subtitle {
  font-size: 1rem;
  opacity: 0.95;
  margin-top: 5px;
}

.main-card {
  max-width: 800px;
  margin: 0 auto;
  background: white;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.15);
}

.upload-section, .env-section, .result-section {
  margin-bottom: 30px;
}

h3 {
  color: #2d3748;
  margin-bottom: 15px;
  font-size: 1.3rem;
}

.upload-buttons {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.upload-btn, .weather-api-btn {
  padding: 12px 24px;
  border-radius: 10px;
  border: none;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
  font-weight: 600;
  display: inline-block;
  text-align: center;
}

.file-btn {
  background: #48bb78;
  color: white;
}

.camera-btn {
  background: #4299e1;
  color: white;
}

.upload-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

.upload-btn span {
  display: block;
}

.preview-container {
  margin-top: 20px;
  text-align: center;
}

.preview-container img {
  max-width: 100%;
  max-height: 400px;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.env-form {
  display: grid;
  gap: 15px;
}

.form-item {
  display: flex;
  flex-direction: column;
}

.form-item label {
  font-weight: 600;
  margin-bottom: 5px;
  color: #4a5568;
}

.form-item input, .form-item select {
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-item input:focus, .form-item select:focus {
  outline: none;
  border-color: #48bb78;
}

.weather-api-btn {
  padding: 10px 20px;
  background: #ed8936;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.weather-api-btn:hover {
  background: #dd6b20;
  transform: translateY(-2px);
}

.diagnose-btn {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, #56ab2f 0%, #a8e063 100%);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.diagnose-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(86, 171, 47, 0.4);
}

.diagnose-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.result-card {
  background: #f7fafc;
  padding: 20px;
  border-radius: 10px;
  border: 2px solid #e2e8f0;
}

.result-item {
  margin-bottom: 20px;
}

.result-item:last-child {
  margin-bottom: 0;
}

.result-item label {
  display: block;
  font-weight: 600;
  color: #4a5568;
  margin-bottom: 8px;
}

.stress-type {
  font-size: 1.2rem;
  color: #2d3748;
  font-weight: bold;
  padding: 10px;
  background: #e6fffa;
  border-radius: 8px;
}

.progress-bar {
  height: 24px;
  background: #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 8px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #48bb78 0%, #38a169 100%);
  transition: width 0.5s ease;
}

.percentage, .confidence {
  font-size: 1.1rem;
  font-weight: bold;
  color: #2d3748;
}

@media (max-width: 768px) {
  .dashboard {
    padding: 10px;
  }

  .header h1 {
    font-size: 1.5rem;
  }

  .subtitle {
    font-size: 0.9rem;
  }

  .main-card {
    padding: 20px;
    border-radius: 15px;
  }

  .upload-buttons {
    flex-direction: column;
  }

  .upload-btn {
    width: 100%;
    padding: 15px 24px;
  }

  h3 {
    font-size: 1.1rem;
  }
}
</style>
