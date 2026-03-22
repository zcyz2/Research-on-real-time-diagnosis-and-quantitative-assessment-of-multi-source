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
          <img v-if="!annotatedImage" :src="previewImage" alt="预览图片">
          <canvas v-else ref="canvasRef" class="annotated-image"></canvas>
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
            <label>胁迫类型概率分布</label>
            <div class="predictions-list">
              <div v-for="pred in result.stress_predictions" :key="pred.type" class="prediction-item">
                <div class="prediction-header">
                  <span class="stress-name">{{ getStressTypeLabel(pred.type) }}</span>
                  <span class="probability">{{ pred.probability }}%</span>
                </div>
                <div class="progress-bar">
                  <div class="progress-fill" :style="{ width: pred.probability + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
          <div class="result-item">
            <label>💡 诊断建议</label>
            <div class="suggestions">
              {{ getSuggestions(result.stress_predictions) }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { diagnoseImage } from '../api/diagnosis'

const envData = ref({ temperature: 25, humidity: 60, condition: 'sunny' })
const result = ref(null)
const imageBase64 = ref('')
const previewImage = ref('')
const annotatedImage = ref(false)
const canvasRef = ref(null)

// 胁迫类型双语映射（中文在前）
const stressTypeMap = {
  'drought': '干旱胁迫（Drought Stress）',
  'nutrient': '营养缺乏（Nutrient Deficiency）',
  'disease': '病害（Disease）',
  'pest': '虫害（Pest）',
  'heat': '高温胁迫（Heat Stress）',
  'cold': '低温胁迫（Cold Stress）',
  'healthy': '健康（Healthy）'
}

// 建议映射
const suggestionMap = {
  'drought': '建议增加灌溉频率，保持土壤湿润。可以使用滴灌系统提高水分利用效率，并在土壤表面覆盖有机物以减少水分蒸发。',
  'nutrient': '建议施加平衡肥料，补充氮、磷、钾等营养元素。可进行土壤测试以确定具体缺乏的营养成分，并针对性施肥。',
  'disease': '建议及时清除病叶，使用适当的杀菌剂。保持良好的通风环境，避免过度密植。定期检查植株健康状况。',
  'pest': '建议使用生物防治或化学农药控制虫害。可以引入天敌昆虫，或使用环保型杀虫剂。定期检查叶片背面和茎部。',
  'heat': '建议增加遮阴措施，提高灌溉频率。可以使用遮阳网降低温度，在高温时段增加喷雾降温。',
  'cold': '建议采取保温措施，如覆盖保温材料或移至温暖环境。可以使用温室或塑料薄膜保护植株，避免霜冻伤害。',
  'healthy': '植株状态良好！建议继续保持当前的养护方式，定期检查植株健康状况，预防性地进行病虫害防治。'
}

const getStressTypeLabel = (type) => {
  return stressTypeMap[type] || type
}

const getSuggestions = (predictions) => {
  if (!predictions || predictions.length === 0) return ''
  const topPrediction = predictions[0]
  return suggestionMap[topPrediction.type] || '请咨询专业人员获取更详细的建议。'
}

const handleImageUpload = (e) => {
  const file = e.target.files[0]
  if (!file) return

  // 重置状态
  annotatedImage.value = false
  result.value = null

  // 压缩图片
  const reader = new FileReader()
  reader.onload = (event) => {
    const img = new Image()
    img.onload = () => {
      const canvas = document.createElement('canvas')
      const maxSize = 1024
      let width = img.width
      let height = img.height

      if (width > height && width > maxSize) {
        height = (height * maxSize) / width
        width = maxSize
      } else if (height > maxSize) {
        width = (width * maxSize) / height
        height = maxSize
      }

      canvas.width = width
      canvas.height = height
      const ctx = canvas.getContext('2d')
      ctx.drawImage(img, 0, 0, width, height)

      const compressedBase64 = canvas.toDataURL('image/jpeg', 0.8)
      imageBase64.value = compressedBase64
      previewImage.value = compressedBase64
    }
    img.src = event.target.result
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
    console.log('开始诊断，图片大小:', imageBase64.value.length, '字节')
    const response = await diagnoseImage(imageBase64.value, envData.value)
    console.log('诊断结果:', response)

    // 转换后端数据格式为前端期望的格式
    result.value = {
      ...response,
      stress_predictions: [{
        type: response.stress_type,
        probability: (response.confidence * 100).toFixed(1)
      }]
    }

    drawBoundingBoxes(response.bounding_boxes || [])
  } catch (err) {
    const errorMsg = err.response?.data?.detail || err.message || '未知错误'
    alert('诊断失败: ' + errorMsg)
    console.error('诊断错误详情:', err)
  }
}

const drawBoundingBoxes = async (boxes) => {
  console.log('边界框数据:', boxes)

  // 先设置为 true，让 canvas 元素渲染
  annotatedImage.value = true

  // 等待 DOM 更新
  await nextTick()

  const img = new Image()
  img.onload = () => {
    const canvas = canvasRef.value
    if (!canvas) {
      console.error('Canvas 元素未找到')
      return
    }

    // 计算缩放比例，保持显示尺寸
    const maxWidth = 800
    const maxHeight = 400
    let width = img.width
    let height = img.height

    if (width > maxWidth || height > maxHeight) {
      const ratio = Math.min(maxWidth / width, maxHeight / height)
      width = width * ratio
      height = height * ratio
    }

    canvas.width = width
    canvas.height = height
    const ctx = canvas.getContext('2d')

    // 绘制原图（缩放）
    ctx.drawImage(img, 0, 0, width, height)

    // 绘制边界框（按比例缩放）
    if (boxes && boxes.length > 0) {
      const scaleX = width / img.width
      const scaleY = height / img.height

      ctx.strokeStyle = '#ff0000'
      ctx.lineWidth = 3
      boxes.forEach(box => {
        const [x1, y1, x2, y2] = box
        const scaledX1 = x1 * scaleX
        const scaledY1 = y1 * scaleY
        const scaledWidth = (x2 - x1) * scaleX
        const scaledHeight = (y2 - y1) * scaleY
        console.log('绘制边界框:', { x1: scaledX1, y1: scaledY1, width: scaledWidth, height: scaledHeight })
        ctx.strokeRect(scaledX1, scaledY1, scaledWidth, scaledHeight)
      })
      console.log(`已绘制 ${boxes.length} 个边界框`)
    } else {
      console.log('没有检测到边界框')
    }
  }
  img.onerror = () => {
    console.error('图片加载失败')
  }
  img.src = previewImage.value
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
  margin-bottom: 15px;
  font-size: 1.1rem;
}

.predictions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.prediction-item {
  background: white;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.prediction-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.stress-name {
  font-weight: 600;
  color: #2d3748;
  font-size: 0.95rem;
}

.probability {
  font-weight: bold;
  color: #48bb78;
  font-size: 1rem;
}

.suggestions {
  background: #fffbeb;
  border-left: 4px solid #f59e0b;
  padding: 15px;
  border-radius: 8px;
  color: #78350f;
  line-height: 1.6;
}

.annotated-image {
  max-width: 100%;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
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
