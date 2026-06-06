<template>
  <div class="digital-human-view">
    <div class="page-header">
      <h2>数字人配置</h2>
      <p>管理数字人的外观、性格和语音配置</p>
    </div>

    <el-row :gutter="20">
      <!-- 配置列表 -->
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>配置列表</span>
              <el-button type="primary" size="small" @click="showAddDialog">
                <el-icon><Plus /></el-icon>
                新增
              </el-button>
            </div>
          </template>

          <div class="config-list">
            <div
              v-for="config in configs"
              :key="config.id"
              class="config-item"
              :class="{ active: currentConfig?.id === config.id }"
              @click="selectConfig(config)"
            >
              <div class="config-info">
                <div class="config-name">
                  {{ config.name }}
                  <el-tag v-if="config.is_default" type="success" size="small">默认</el-tag>
                </div>
                <div class="config-personality">
                  {{ getPersonalityName(config.personality) }}
                </div>
              </div>
              <el-dropdown @command="(cmd) => handleCommand(cmd, config)">
                <el-icon><MoreFilled /></el-icon>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="edit">编辑</el-dropdown-item>
                    <el-dropdown-item command="default">设为默认</el-dropdown-item>
                    <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 配置详情 -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <span>配置详情</span>
          </template>

          <div v-if="currentConfig" class="config-detail">
            <el-form :model="currentConfig" label-width="100px">
              <!-- 基本信息 -->
              <el-divider content-position="left">基本信息</el-divider>

              <el-form-item label="配置名称">
                <el-input v-model="currentConfig.name" />
              </el-form-item>

              <el-form-item label="性格类型">
                <el-select v-model="currentConfig.personality" style="width: 100%">
                  <el-option label="活泼型" value="lively" />
                  <el-option label="知性型" value="intellectual" />
                  <el-option label="幽默型" value="humorous" />
                  <el-option label="温柔型" value="gentle" />
                </el-select>
              </el-form-item>

              <el-form-item label="设为默认">
                <el-switch v-model="currentConfig.is_default" />
              </el-form-item>

              <!-- 语音配置 -->
              <el-divider content-position="left">语音配置</el-divider>

              <el-form-item label="语音">
                <el-select v-model="currentConfig.voice_id" style="width: 100%">
                  <el-option
                    v-for="voice in voices"
                    :key="voice.id"
                    :label="`${voice.name}（${voice.description}）`"
                    :value="voice.id"
                  />
                </el-select>
              </el-form-item>

              <el-form-item label="语速">
                <el-slider
                  v-model="currentConfig.voice_speed"
                  :min="0.5"
                  :max="2"
                  :step="0.1"
                  show-input
                />
              </el-form-item>

              <el-form-item label="音调">
                <el-slider
                  v-model="currentConfig.voice_pitch"
                  :min="0.5"
                  :max="2"
                  :step="0.1"
                  show-input
                />
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="testVoice">
                  测试语音
                </el-button>
              </el-form-item>

              <!-- 外观配置 -->
              <el-divider content-position="left">外观配置</el-divider>

              <el-form-item label="服装">
                <el-radio-group v-model="currentConfig.appearance.costume">
                  <el-radio-button label="traditional">传统汉服</el-radio-button>
                  <el-radio-button label="modern">现代服装</el-radio-button>
                  <el-radio-button label="monk">僧袍</el-radio-button>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="发型">
                <el-radio-group v-model="currentConfig.appearance.hairstyle">
                  <el-radio-button label="long">长发</el-radio-button>
                  <el-radio-button label="short">短发</el-radio-button>
                  <el-radio-button label="bun">发髻</el-radio-button>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="配饰">
                <el-checkbox-group v-model="currentConfig.appearance.accessories">
                  <el-checkbox label="necklace">项链</el-checkbox>
                  <el-checkbox label="bracelet">手镯</el-checkbox>
                  <el-checkbox label="earring">耳环</el-checkbox>
                </el-checkbox-group>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="saveConfig">
                  保存配置
                </el-button>
                <el-button @click="previewConfig">
                  预览效果
                </el-button>
              </el-form-item>
            </el-form>
          </div>

          <div v-else class="no-config">
            <el-empty description="请选择或创建一个配置" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 预览对话框 -->
    <el-dialog
      v-model="previewVisible"
      title="数字人预览"
      width="800px"
    >
      <div class="preview-container">
        <div class="preview-avatar">
          <img src="@/assets/images/digital-human-preview.png" alt="数字人预览" />
        </div>
        <div class="preview-info">
          <h3>{{ currentConfig?.name }}</h3>
          <p>性格：{{ getPersonalityName(currentConfig?.personality) }}</p>
          <p>语音：{{ getVoiceName(currentConfig?.voice_id) }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { digitalHumanApi, voiceApi } from '@/api'

const configs = ref([])
const currentConfig = ref(null)
const voices = ref([])
const previewVisible = ref(false)

const loadConfigs = async () => {
  try {
    const data = await digitalHumanApi.listConfigs()
    configs.value = data.configs

    if (configs.value.length > 0 && !currentConfig.value) {
      selectConfig(configs.value[0])
    }
  } catch (err) {
    console.error('加载配置失败:', err)
    // 使用默认配置
    configs.value = [
      {
        id: 1,
        name: '默认配置',
        personality: 'default',
        voice_id: 'zh-CN-XiaoxiaoNeural',
        voice_speed: 1.0,
        voice_pitch: 1.0,
        appearance: {
          costume: 'traditional',
          hairstyle: 'long',
          accessories: []
        },
        is_default: true
      }
    ]
    selectConfig(configs.value[0])
  }
}

const loadVoices = async () => {
  try {
    const data = await voiceApi.listVoices()
    voices.value = data.voices
  } catch (err) {
    console.error('加载语音列表失败:', err)
    voices.value = [
      { id: 'zh-CN-XiaoxiaoNeural', name: '晓晓', description: '活泼、热情' },
      { id: 'zh-CN-XiaoyiNeural', name: '晓伊', description: '温柔、体贴' },
      { id: 'zh-CN-YunxiNeural', name: '云希', description: '沉稳、专业' },
      { id: 'zh-CN-YunjianNeural', name: '云健', description: '活力、自信' }
    ]
  }
}

const selectConfig = (config) => {
  currentConfig.value = {
    ...config,
    appearance: config.appearance || {
      costume: 'traditional',
      hairstyle: 'long',
      accessories: []
    }
  }
}

const showAddDialog = () => {
  const newConfig = {
    id: Date.now(),
    name: '新配置',
    personality: 'default',
    voice_id: 'zh-CN-XiaoxiaoNeural',
    voice_speed: 1.0,
    voice_pitch: 1.0,
    appearance: {
      costume: 'traditional',
      hairstyle: 'long',
      accessories: []
    },
    is_default: false
  }

  configs.value.push(newConfig)
  selectConfig(newConfig)
}

const handleCommand = async (command, config) => {
  switch (command) {
    case 'edit':
      selectConfig(config)
      break
    case 'default':
      try {
        await digitalHumanApi.updateConfig(config.id, { is_default: true })
        ElMessage.success('已设为默认')
        loadConfigs()
      } catch (err) {
        ElMessage.error('操作失败')
      }
      break
    case 'delete':
      try {
        await ElMessageBox.confirm('确定要删除该配置吗？', '提示', {
          type: 'warning'
        })
        await digitalHumanApi.deleteConfig(config.id)
        ElMessage.success('删除成功')
        loadConfigs()
      } catch (err) {
        if (err !== 'cancel') {
          ElMessage.error('删除失败')
        }
      }
      break
  }
}

const saveConfig = async () => {
  try {
    if (currentConfig.value.id) {
      await digitalHumanApi.updateConfig(currentConfig.value.id, currentConfig.value)
    } else {
      await digitalHumanApi.createConfig(currentConfig.value)
    }
    ElMessage.success('保存成功')
    loadConfigs()
  } catch (err) {
    ElMessage.error('保存失败')
  }
}

const testVoice = async () => {
  try {
    const data = await voiceApi.synthesize({
      text: '您好，我是灵山胜境的AI导游小灵，很高兴为您服务！',
      voice: currentConfig.value.voice_id,
      speed: currentConfig.value.voice_speed,
      pitch: currentConfig.value.voice_pitch
    })

    // 播放测试音频
    const audio = new Audio(data.audio_url)
    audio.play()

    ElMessage.success('语音测试成功')
  } catch (err) {
    ElMessage.error('语音测试失败')
  }
}

const previewConfig = () => {
  previewVisible.value = true
}

const getPersonalityName = (personality) => {
  const map = {
    default: '默认',
    lively: '活泼型',
    intellectual: '知性型',
    humorous: '幽默型',
    gentle: '温柔型'
  }
  return map[personality] || personality
}

const getVoiceName = (voiceId) => {
  const voice = voices.value.find(v => v.id === voiceId)
  return voice ? voice.name : voiceId
}

onMounted(() => {
  loadConfigs()
  loadVoices()
})
</script>

<style scoped lang="scss">
.digital-human-view {
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .config-list {
    max-height: 600px;
    overflow-y: auto;
  }

  .config-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px;
    border-bottom: 1px solid #f0f0f0;
    cursor: pointer;
    transition: background-color 0.2s;

    &:hover {
      background-color: #f5f7fa;
    }

    &.active {
      background-color: #ecf5ff;
      border-left: 3px solid #409eff;
    }
  }

  .config-info {
    flex: 1;
  }

  .config-name {
    font-size: 16px;
    font-weight: bold;
    color: #333;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .config-personality {
    font-size: 14px;
    color: #666;
  }

  .config-detail {
    max-height: 600px;
    overflow-y: auto;
  }

  .no-config {
    padding: 40px;
  }

  .preview-container {
    display: flex;
    align-items: center;
    gap: 40px;
    padding: 20px;
  }

  .preview-avatar {
    width: 300px;
    height: 400px;
    background-color: #f5f7fa;
    border-radius: 12px;
    overflow: hidden;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }

  .preview-info {
    h3 {
      font-size: 24px;
      margin-bottom: 16px;
    }

    p {
      font-size: 16px;
      color: #666;
      margin-bottom: 8px;
    }
  }
}
</style>
