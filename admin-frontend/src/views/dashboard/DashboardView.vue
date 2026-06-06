<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #409eff">
            <el-icon size="28"><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.todayVisits }}</div>
            <div class="stat-label">今日访问</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #67c23a">
            <el-icon size="28"><ChatDotRound /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalConversations }}</div>
            <div class="stat-label">总对话数</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #e6a23c">
            <el-icon size="28"><Star /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.avgSatisfaction }}</div>
            <div class="stat-label">平均满意度</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background-color: #f56c6c">
            <el-icon size="28"><UserFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.totalUsers }}</div>
            <div class="stat-label">总用户数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <!-- 访问趋势 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>访问趋势</span>
              <el-radio-group v-model="trendPeriod" size="small">
                <el-radio-button label="week">近7天</el-radio-button>
                <el-radio-button label="month">近30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div class="chart-container">
            <v-chart :option="trendChartOption" autoresize />
          </div>
        </el-card>
      </el-col>

      <!-- 情感分布 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>情感分布</span>
          </template>
          <div class="chart-container">
            <v-chart :option="emotionChartOption" autoresize />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <!-- 热门问题 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>热门问题TOP10</span>
          </template>
          <div class="hot-questions">
            <div
              v-for="(item, index) in hotQuestions"
              :key="index"
              class="question-item"
            >
              <span class="question-rank" :class="{ 'top-3': index < 3 }">
                {{ index + 1 }}
              </span>
              <span class="question-text">{{ item.question }}</span>
              <span class="question-count">{{ item.count }}次</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 热门景点 -->
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>热门景点TOP10</span>
          </template>
          <div class="chart-container">
            <v-chart :option="attractionChartOption" autoresize />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 实时对话监控 -->
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>实时对话监控</span>
              <el-tag type="success" size="small">在线</el-tag>
            </div>
          </template>
          <div class="realtime-conversations">
            <div
              v-for="(conv, index) in realtimeConversations"
              :key="index"
              class="conv-item"
            >
              <div class="conv-header">
                <span class="conv-user">{{ conv.userName }}</span>
                <span class="conv-time">{{ conv.time }}</span>
                <el-tag :type="getEmotionType(conv.emotion)" size="small">
                  {{ conv.emotion }}
                </el-tag>
              </div>
              <div class="conv-content">
                <div class="conv-question">
                  <span class="label">用户：</span>
                  {{ conv.question }}
                </div>
                <div class="conv-answer">
                  <span class="label">小灵：</span>
                  {{ conv.answer }}
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart, BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'

use([
  CanvasRenderer,
  LineChart,
  PieChart,
  BarChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const trendPeriod = ref('week')

// 统计数据
const stats = reactive({
  todayVisits: 1256,
  totalConversations: 45892,
  avgSatisfaction: 4.2,
  totalUsers: 8934
})

// 热门问题
const hotQuestions = ref([
  { question: '灵山大佛有多高？', count: 856 },
  { question: '灵山梵宫有什么特色？', count: 723 },
  { question: '门票多少钱？', count: 698 },
  { question: '九龙灌浴几点表演？', count: 645 },
  { question: '推荐游玩路线', count: 589 },
  { question: '祥符禅寺的历史', count: 534 },
  { question: '五印坛城是什么？', count: 478 },
  { question: '附近有什么好吃的？', count: 423 },
  { question: '停车方便吗？', count: 389 },
  { question: '适合带小孩去吗？', count: 356 }
])

// 实时对话
const realtimeConversations = ref([
  {
    userName: '游客A',
    time: '刚刚',
    emotion: '开心',
    question: '灵山大佛有多高？',
    answer: '灵山大佛高88米，是目前世界上最高大的露天青铜释迦牟尼立像。'
  },
  {
    userName: '游客B',
    time: '1分钟前',
    emotion: '平静',
    question: '推荐一下游览路线',
    answer: '根据您的时间，我推荐历史文化路线：灵山大照壁→祥符禅寺→灵山大佛→灵山梵宫→五印坛城，大约需要6小时。'
  },
  {
    userName: '游客C',
    time: '3分钟前',
    emotion: '困惑',
    question: '九龙灌浴几点有表演？',
    answer: '九龙灌浴每日有4-5场表演，建议您提前到达占据观赏位置。具体时间请以景区公告为准。'
  }
])

// 访问趋势图表配置
const trendChartOption = computed(() => ({
  tooltip: {
    trigger: 'axis'
  },
  xAxis: {
    type: 'category',
    data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: '访问量',
      type: 'line',
      smooth: true,
      data: [820, 932, 901, 1234, 1290, 1530, 1620],
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ]
        }
      },
      itemStyle: {
        color: '#409eff'
      }
    }
  ]
}))

// 情感分布图表配置
const emotionChartOption = computed(() => ({
  tooltip: {
    trigger: 'item'
  },
  legend: {
    orient: 'vertical',
    left: 'left'
  },
  series: [
    {
      name: '情感分布',
      type: 'pie',
      radius: '50%',
      data: [
        { value: 35, name: '开心' },
        { value: 30, name: '平静' },
        { value: 15, name: '兴奋' },
        { value: 10, name: '困惑' },
        { value: 7, name: '疲惫' },
        { value: 3, name: '不满' }
      ],
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }
  ]
}))

// 热门景点图表配置
const attractionChartOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow'
    }
  },
  xAxis: {
    type: 'value'
  },
  yAxis: {
    type: 'category',
    data: ['百子戏弥勒', '佛手广场', '祥符禅寺', '五印坛城', '九龙灌浴', '灵山梵宫', '灵山大佛'],
    axisLabel: {
      fontSize: 12
    }
  },
  series: [
    {
      name: '访问量',
      type: 'bar',
      data: [1200, 1500, 1800, 2100, 2400, 2800, 3200],
      itemStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 1,
          y2: 0,
          colorStops: [
            { offset: 0, color: '#409eff' },
            { offset: 1, color: '#67c23a' }
          ]
        },
        borderRadius: [0, 4, 4, 0]
      }
    }
  ]
}))

const getEmotionType = (emotion) => {
  const map = {
    '开心': 'success',
    '兴奋': 'success',
    '平静': 'info',
    '困惑': 'warning',
    '疲惫': 'warning',
    '不满': 'danger'
  }
  return map[emotion] || 'info'
}

onMounted(() => {
  // 加载数据
})
</script>

<style scoped lang="scss">
.dashboard {
  .stat-cards {
    margin-bottom: 20px;
  }

  .stat-card {
    :deep(.el-card__body) {
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 20px;
    }
  }

  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
  }

  .stat-info {
    flex: 1;
  }

  .stat-value {
    font-size: 28px;
    font-weight: bold;
    color: #333;
    line-height: 1.2;
  }

  .stat-label {
    font-size: 14px;
    color: #999;
    margin-top: 4px;
  }

  .chart-row {
    margin-bottom: 20px;
  }

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .chart-container {
    height: 300px;
  }

  .hot-questions {
    max-height: 300px;
    overflow-y: auto;
  }

  .question-item {
    display: flex;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child {
      border-bottom: none;
    }
  }

  .question-rank {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background-color: #f0f0f0;
    color: #666;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    margin-right: 12px;
    flex-shrink: 0;

    &.top-3 {
      background-color: #409eff;
      color: #fff;
    }
  }

  .question-text {
    flex: 1;
    font-size: 14px;
    color: #333;
    margin-right: 12px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .question-count {
    font-size: 12px;
    color: #999;
    flex-shrink: 0;
  }

  .realtime-conversations {
    max-height: 400px;
    overflow-y: auto;
  }

  .conv-item {
    padding: 16px;
    border-bottom: 1px solid #f0f0f0;

    &:last-child {
      border-bottom: none;
    }
  }

  .conv-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }

  .conv-user {
    font-weight: bold;
    color: #333;
  }

  .conv-time {
    font-size: 12px;
    color: #999;
  }

  .conv-content {
    background-color: #f5f7fa;
    border-radius: 8px;
    padding: 12px;
  }

  .conv-question,
  .conv-answer {
    font-size: 14px;
    color: #333;
    line-height: 1.6;

    .label {
      font-weight: bold;
      color: #409eff;
    }
  }

  .conv-answer {
    margin-top: 8px;

    .label {
      color: #67c23a;
    }
  }
}
</style>
