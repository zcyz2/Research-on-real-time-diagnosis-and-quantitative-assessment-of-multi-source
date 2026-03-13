<template>
  <div class="history">
    <el-card>
      <h2>诊断历史</h2>
      <el-table :data="records">
        <el-table-column prop="id" label="ID"></el-table-column>
        <el-table-column prop="detected_stress_type" label="胁迫类型"></el-table-column>
        <el-table-column prop="severity_percentage" label="严重程度"></el-table-column>
        <el-table-column prop="created_at" label="时间"></el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getHistory } from '../api/diagnosis'

const records = ref([])
onMounted(async () => {
  records.value = await getHistory()
})
</script>
