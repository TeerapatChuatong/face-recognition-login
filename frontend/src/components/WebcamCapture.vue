<!-- src/components/WebcamCapture.vue -->
<template>
  <div class="webcam-capture">
    <!-- Video -->
    <div class="video-box">
      <video ref="videoElement" autoplay playsinline></video>
      
      <!-- Status Overlay -->
      <div v-if="cameraActive" class="status-bar" :class="statusClass">
        {{ statusText }}
      </div>
      
      <!-- Processing -->
      <div v-if="processing" class="processing">
        <div class="spinner"></div>
      </div>
    </div>

    <!-- Controls -->
    <div class="controls">
      <button v-if="!cameraActive" @click="startCamera" class="btn primary">
        เปิดกล้อง
      </button>
      
      <template v-else>
        <button @click="captureImage" :disabled="processing" class="btn success">
          ถ่ายภาพ
        </button>
        <button @click="stopCamera" class="btn danger">
          ปิดกล้อง
        </button>
      </template>
    </div>

    <!-- Preview (ถ้ามี) -->
    <div v-if="capturedImage" class="preview">
      <img :src="capturedImage" alt="Captured" />
    </div>

    <!-- Error -->
    <p v-if="error" class="error">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { detectFace } from '@/services/api'

const props = defineProps({
  autoDetect: { type: Boolean, default: false }
})

const emit = defineEmits(['image-captured', 'face-detected'])

const videoElement = ref(null)
const cameraActive = ref(false)
const processing = ref(false)
const capturedImage = ref(null)
const faceDetected = ref(false)
const error = ref('')

let stream = null
let detectionInterval = null

const statusClass = computed(() => faceDetected.value ? 'detected' : 'waiting')
const statusText = computed(() => faceDetected.value ? '✓ พบใบหน้า' : '○ รอตรวจจับ...')

const startCamera = async () => {
  try {
    error.value = ''
    stream = await navigator.mediaDevices.getUserMedia({
      video: { width: 640, height: 480, facingMode: 'user' },
      audio: false
    })
    
    if (videoElement.value) {
      videoElement.value.srcObject = stream
      cameraActive.value = true
      
      if (props.autoDetect) startFaceDetection()
    }
  } catch (err) {
    error.value = 'ไม่สามารถเปิดกล้องได้'
  }
}

const stopCamera = () => {
  if (stream) {
    stream.getTracks().forEach(track => track.stop())
    stream = null
  }
  if (detectionInterval) clearInterval(detectionInterval)
  
  cameraActive.value = false
  faceDetected.value = false
  capturedImage.value = null
}

const captureImage = async () => {
  if (!videoElement.value || processing.value) return
  
  processing.value = true
  error.value = ''
  
  try {
    const canvas = document.createElement('canvas')
    canvas.width = videoElement.value.videoWidth
    canvas.height = videoElement.value.videoHeight
    canvas.getContext('2d').drawImage(videoElement.value, 0, 0)
    
    const blob = await new Promise(resolve => {
      canvas.toBlob(resolve, 'image/jpeg', 0.95)
    })
    
    capturedImage.value = canvas.toDataURL('image/jpeg')
    emit('image-captured', blob)
  } catch (err) {
    error.value = 'เกิดข้อผิดพลาด'
  } finally {
    processing.value = false
  }
}

const startFaceDetection = () => {
  detectionInterval = setInterval(async () => {
    if (!videoElement.value || !cameraActive.value || processing.value) return
    
    try {
      const canvas = document.createElement('canvas')
      canvas.width = videoElement.value.videoWidth
      canvas.height = videoElement.value.videoHeight
      canvas.getContext('2d').drawImage(videoElement.value, 0, 0)
      
      const blob = await new Promise(resolve => {
        canvas.toBlob(resolve, 'image/jpeg', 0.7)
      })
      
      const result = await detectFace(blob)
      faceDetected.value = result.has_face
      emit('face-detected', result.has_face)
    } catch (err) {
      console.error('Detection error:', err)
    }
  }, 2000)
}

defineExpose({ startCamera, stopCamera, captureImage })
</script>

<style scoped>
.webcam-capture {
  max-width: 640px;
  margin: 0 auto;
}

.video-box {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 15px;
}

video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transform: scaleX(-1);
}

.status-bar {
  position: absolute;
  top: 10px;
  right: 10px;
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 600;
}

.status-bar.waiting {
  background: rgba(255, 152, 0, 0.9);
  color: white;
}

.status-bar.detected {
  background: rgba(76, 175, 80, 0.9);
  color: white;
}

.processing {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.controls {
  display: flex;
  gap: 10px;
  justify-content: center;
  margin-bottom: 15px;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  min-width: 120px;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn.primary {
  background: #2196F3;
  color: white;
}

.btn.success {
  background: #4CAF50;
  color: white;
}

.btn.danger {
  background: #f44336;
  color: white;
}

.preview {
  margin-top: 15px;
  text-align: center;
}

.preview img {
  max-width: 300px;
  width: 100%;
  border-radius: 4px;
  border: 2px solid #ddd;
}

.error {
  color: #f44336;
  text-align: center;
  margin-top: 10px;
  padding: 10px;
  background: #ffebee;
  border-radius: 4px;
}

@media (max-width: 768px) {
  .btn {
    padding: 10px 16px;
    font-size: 14px;
    min-width: 100px;
  }
}
</style>