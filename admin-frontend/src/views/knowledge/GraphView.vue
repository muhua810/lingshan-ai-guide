<template>
  <div class="graph-view">
    <div class="page-header">
      <h2>知识图谱</h2>
      <p>可视化展示景区知识关系网络</p>
    </div>

    <!-- 图谱容器 -->
    <el-card shadow="hover" class="graph-card">
      <template #header>
        <div class="card-header">
          <span>知识图谱可视化</span>
          <div class="graph-controls">
            <el-button-group>
              <el-button @click="zoomIn">
                <el-icon><ZoomIn /></el-icon>
              </el-button>
              <el-button @click="zoomOut">
                <el-icon><ZoomOut /></el-icon>
              </el-button>
              <el-button @click="resetZoom">
                <el-icon><RefreshRight /></el-icon>
              </el-button>
            </el-button-group>

            <el-select v-model="layoutType" style="width: 120px; margin-left: 12px">
              <el-option label="力导向图" value="force" />
              <el-option label="圆形布局" value="circular" />
            </el-select>
          </div>
        </div>
      </template>

      <div ref="graphContainer" class="graph-container"></div>
    </el-card>

    <!-- 节点信息 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>节点列表</span>
          </template>
          <el-table :data="nodes" style="width: 100%" max-height="400">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="label" label="名称" />
            <el-table-column prop="type" label="类型" width="120">
              <template #default="{ row }">
                <el-tag :type="getNodeType(row.type)">
                  {{ getNodeTypeName(row.type) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>关系列表</span>
          </template>
          <el-table :data="edges" style="width: 100%" max-height="400">
            <el-table-column label="起点" width="150">
              <template #default="{ row }">
                {{ getNodeLabel(row.source) }}
              </template>
            </el-table-column>
            <el-table-column prop="relation" label="关系" width="120" />
            <el-table-column label="终点" width="150">
              <template #default="{ row }">
                {{ getNodeLabel(row.target) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { knowledgeApi } from '@/api'

const graphContainer = ref(null)
const layoutType = ref('force')
let chart = null

const nodes = ref([
  { id: 1, label: '灵山大佛', type: 'attraction' },
  { id: 2, label: '灵山梵宫', type: 'attraction' },
  { id: 3, label: '九龙灌浴', type: 'attraction' },
  { id: 4, label: '五印坛城', type: 'attraction' },
  { id: 5, label: '祥符禅寺', type: 'attraction' },
  { id: 6, label: '佛教文化', type: 'concept' },
  { id: 7, label: '玄奘法师', type: 'person' },
  { id: 8, label: '赵朴初', type: 'person' },
  { id: 9, label: '五方五佛', type: 'concept' },
  { id: 10, label: '藏传佛教', type: 'concept' }
])

const edges = ref([
  { source: 1, target: 6, relation: '属于' },
  { source: 2, target: 6, relation: '属于' },
  { source: 3, target: 6, relation: '相关' },
  { source: 4, target: 10, relation: '属于' },
  { source: 5, target: 7, relation: '创建' },
  { source: 1, target: 8, relation: '题词' },
  { source: 1, target: 9, relation: '体现' },
  { source: 5, target: 1, relation: '相邻' },
  { source: 2, target: 3, relation: '相邻' }
])

const initChart = () => {
  if (!graphContainer.value) return

  chart = echarts.init(graphContainer.value)
  updateChart()
}

const updateChart = () => {
  if (!chart) return

  const nodeData = nodes.value.map(node => ({
    id: node.id.toString(),
    name: node.label,
    symbolSize: node.type === 'attraction' ? 50 : 30,
    category: node.type === 'attraction' ? 0 : node.type === 'concept' ? 1 : 2,
    itemStyle: {
      color: node.type === 'attraction' ? '#409eff' :
             node.type === 'concept' ? '#67c23a' : '#e6a23c'
    }
  }))

  const edgeData = edges.value.map(edge => ({
    source: edge.source.toString(),
    target: edge.target.toString(),
    label: {
      show: true,
      formatter: edge.relation,
      fontSize: 10
    }
  }))

  const option = {
    tooltip: {
      trigger: 'item'
    },
    legend: {
      data: ['景点', '概念', '人物'],
      orient: 'vertical',
      left: 10,
      top: 20
    },
    series: [
      {
        type: 'graph',
        layout: layoutType.value,
        data: nodeData,
        links: edgeData,
        categories: [
          { name: '景点' },
          { name: '概念' },
          { name: '人物' }
        ],
        roam: true,
        label: {
          show: true,
          position: 'right'
        },
        lineStyle: {
          color: 'source',
          curveness: 0.3
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: {
            width: 4
          }
        },
        force: {
          repulsion: 200,
          edgeLength: 150
        }
      }
    ]
  }

  chart.setOption(option)
}

const zoomIn = () => {
  if (!chart) return
  const option = chart.getOption()
  const zoom = option.series[0].zoom || 1
  chart.setOption({
    series: [{ zoom: zoom * 1.2 }]
  })
}

const zoomOut = () => {
  if (!chart) return
  const option = chart.getOption()
  const zoom = option.series[0].zoom || 1
  chart.setOption({
    series: [{ zoom: zoom / 1.2 }]
  })
}

const resetZoom = () => {
  if (!chart) return
  chart.setOption({
    series: [{ zoom: 1 }]
  })
}

const getNodeType = (type) => {
  const map = {
    attraction: '',
    concept: 'success',
    person: 'warning'
  }
  return map[type] || ''
}

const getNodeTypeName = (type) => {
  const map = {
    attraction: '景点',
    concept: '概念',
    person: '人物'
  }
  return map[type] || type
}

const getNodeLabel = (id) => {
  const node = nodes.value.find(n => n.id === id)
  return node ? node.label : id
}

onMounted(async () => {
  initChart()

  // 加载知识图谱数据
  try {
    const data = await knowledgeApi.getGraph()
    if (data && data.nodes) {
      nodes.value = data.nodes
      edges.value = data.edges
      updateChart()
    }
  } catch (err) {
    console.log('使用默认知识图谱数据')
  }

  window.addEventListener('resize', () => {
    chart?.resize()
  })
})

onUnmounted(() => {
  chart?.dispose()
  window.removeEventListener('resize', () => {
    chart?.resize()
  })
})
</script>

<style scoped lang="scss">
.graph-view {
  .graph-card {
    :deep(.el-card__body) {
      padding: 0;
    }
  }

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .graph-controls {
    display: flex;
    align-items: center;
  }

  .graph-container {
    height: 500px;
    width: 100%;
  }
}
</style>
